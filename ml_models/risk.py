import functools
import pickle
import struct
from pathlib import Path

import joblib
import numpy
import sklearn
from django.conf import settings

ARTIFACT_DIR = Path(settings.BASE_DIR) / 'ml_models' / 'artifacts'

DAMAGED_ARTIFACT_ERRORS = (
    OSError, EOFError, ValueError, KeyError, TypeError, AttributeError, ImportError, IndexError,
    struct.error, pickle.UnpicklingError,
)

GENDER_CODES = {'E': 1, 'A': 0}

NOSHOW_COLUMNS = {
    'yosh': 'Age',
    'jins': 'Gender',
    'kunlar_farqi': 'days_ahead',
    'sms_yuborildi': 'SMS_received',
    'gipertoniya': 'Hipertension',
    'qand_kasalligi': 'Diabetes',
}

DIABETES_COLUMNS = {
    'pregnancies': 'Pregnancies',
    'glucose': 'Glucose',
    'blood_pressure': 'BloodPressure',
    'skin_thickness': 'SkinThickness',
    'insulin': 'Insulin',
    'bmi': 'BMI',
    'diabetes_pedigree': 'DiabetesPedigreeFunction',
    'yosh': 'Age',
}

HEART_COLUMNS = {
    'yosh': 'age',
    'jins': 'sex',
    'chest_pain_type': 'cp',
    'resting_bp': 'trestbps',
    'cholesterol': 'chol',
    'fasting_blood_sugar': 'fbs',
    'rest_ecg': 'restecg',
    'max_heart_rate': 'thalach',
    'exercise_angina': 'exang',
    'oldpeak': 'oldpeak',
    'slope': 'slope',
    'num_vessels': 'ca',
    'thal': 'thal',
}


def risk_level(probability):
    if probability < 0.3:
        level, label, badge_class = 'low', 'Past xavf', 'badge-success'
    elif probability < 0.7:
        level, label, badge_class = 'mid', "O'rta xavf", 'badge-warning'
    else:
        level, label, badge_class = 'high', 'Yuqori xavf', 'badge-danger'
    return {
        'level': level,
        'label': label,
        'badge_class': badge_class,
        'percentage': f"{probability * 100:.1f}%",
    }


def _is_usable(artifact):
    return (
        isinstance(artifact, dict)
        and artifact.get('sklearn') == sklearn.__version__
        and artifact.get('numpy') == numpy.__version__
        and isinstance(artifact.get('features'), list)
        and callable(getattr(artifact.get('pipeline'), 'predict_proba', None))
    )


@functools.lru_cache(maxsize=None)
def _load(path):
    if not path.is_file():
        raise FileNotFoundError(path)
    try:
        artifact = joblib.load(path)
    except DAMAGED_ARTIFACT_ERRORS:
        raise ValueError('damaged artifact') from None
    if not _is_usable(artifact):
        raise ValueError('artifact was trained with other library versions')
    return artifact


def _probability(name, row):
    try:
        artifact = _load(ARTIFACT_DIR / f'{name}.joblib')
    except (FileNotFoundError, ValueError):
        return None
    values = [row.get(column) for column in artifact['features']]
    sample = numpy.array([[numpy.nan if value is None else value for value in values]], dtype=float)
    return float(artifact['pipeline'].predict_proba(sample)[0][1])


def is_ready():
    try:
        for name in ('noshow', 'diabetes', 'heart'):
            _load(ARTIFACT_DIR / f'{name}.joblib')
    except (FileNotFoundError, ValueError):
        return False
    return True


def predict_noshow(features):
    row = {column: features.get(key) for key, column in NOSHOW_COLUMNS.items()}
    row['Gender'] = GENDER_CODES.get(features.get('jins'))
    return _probability('noshow', row)


def predict_diabetes(features):
    row = {column: features.get(key) for key, column in DIABETES_COLUMNS.items()}
    return _probability('diabetes', row)


def predict_heart(features):
    row = {column: features.get(key) for key, column in HEART_COLUMNS.items()}
    row['sex'] = GENDER_CODES.get(features.get('jins'))
    return _probability('heart', row)
