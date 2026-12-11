from datetime import datetime, timezone

import joblib
import numpy
import pandas
import sklearn
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

FOLDS = 5
TEST_SHARE = 0.2
SEED = 42
NOT_MEASURED = ['Glucose', 'BloodPressure', 'SkinThickness', 'Insulin', 'BMI']


def prepare_noshow(frame):
    frame = frame.copy()
    scheduled = pandas.to_datetime(frame['ScheduledDay']).dt.normalize()
    appointment = pandas.to_datetime(frame['AppointmentDay']).dt.normalize()
    frame['days_ahead'] = (appointment - scheduled).dt.days
    frame['Age'] = frame['Age'].where(frame['Age'] >= 0)
    frame['Gender'] = frame['Gender'].map({'M': 1, 'F': 0})
    frame['No-show'] = frame['No-show'].map({'Yes': 1, 'No': 0})
    frame['SMS_received'] = frame['SMS_received'].astype(int)
    return frame[frame['days_ahead'] >= 0]


def prepare_diabetes(frame):
    frame = frame.copy()
    frame[NOT_MEASURED] = frame[NOT_MEASURED].replace(0, numpy.nan)
    return frame


def prepare_heart(frame):
    return frame.drop_duplicates()


DATASETS = {
    'noshow': {
        'file': 'noshowappointments.csv',
        'features': ['Age', 'Gender', 'days_ahead', 'SMS_received', 'Hipertension', 'Diabetes'],
        'target': 'No-show',
        'prepare': prepare_noshow,
    },
    'diabetes': {
        'file': 'diabetes.csv',
        'features': [
            'Pregnancies', 'Glucose', 'BloodPressure', 'SkinThickness', 'Insulin', 'BMI', 'DiabetesPedigreeFunction', 'Age',
        ],
        'target': 'Outcome',
        'prepare': prepare_diabetes,
    },
    'heart': {
        'file': 'heart.csv',
        'features': ['age', 'sex', 'cp', 'trestbps', 'chol', 'fbs', 'restecg', 'thalach', 'exang', 'oldpeak', 'slope', 'ca', 'thal'],
        'target': 'target',
        'prepare': prepare_heart,
    },
}


def load_dataset(name, path):
    return DATASETS[name]['prepare'](pandas.read_csv(path))


def build_pipeline(classifier):
    return Pipeline([
        ('imputer', SimpleImputer(strategy='median')),
        ('scaler', StandardScaler()),
        ('classifier', classifier),
    ])


def fit_model(frame, features, target):
    x = frame[features].to_numpy(dtype=float)
    y = frame[target].to_numpy()
    x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=TEST_SHARE, random_state=SEED)
    candidates = [
        LogisticRegression(),
        RandomForestClassifier(n_estimators=200, min_samples_leaf=20, n_jobs=-1, random_state=SEED),
    ]
    winner, best_auc = None, float('-inf')
    for classifier in candidates:
        auc = cross_val_score(build_pipeline(classifier), x_train, y_train, cv=FOLDS, scoring='roc_auc').mean()
        if auc > best_auc:
            winner, best_auc = classifier, auc
    pipeline = build_pipeline(CalibratedClassifierCV(winner, method='sigmoid', cv=FOLDS))
    pipeline.fit(x_train, y_train)
    probabilities = pipeline.predict_proba(x_test)[:, 1]
    return {
        'pipeline': pipeline,
        'features': features,
        'trained_at': datetime.now(timezone.utc).isoformat(),
        'sklearn': sklearn.__version__,
        'numpy': numpy.__version__,
        'auc': float(roc_auc_score(y_test, probabilities)),
        'brier': float(brier_score_loss(y_test, probabilities)),
        'rows': len(x_train),
    }


def save_artifact(artifact, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(artifact, path)
    return path
