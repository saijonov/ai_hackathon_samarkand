import shutil
import tempfile
from datetime import datetime
from io import StringIO
from pathlib import Path
from unittest import mock

import joblib
import numpy
import pandas
import sklearn
from django.core.management import call_command
from django.test import SimpleTestCase, override_settings
from sklearn.calibration import CalibratedClassifierCV
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler

from ml_models import risk, training

MODEL_NAMES = ('noshow', 'diabetes', 'heart')
ARTIFACT_KEYS = ['auc', 'brier', 'features', 'numpy', 'pipeline', 'rows', 'sklearn', 'trained_at']


class RecordingPipeline:
    samples = []

    def predict_proba(self, sample):
        self.samples.append(sample)
        return [[0.75, 0.25]]


def write_csv(path, frame):
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False)


def noshow_csv_frame(rows):
    rng = numpy.random.default_rng(1)
    days = rng.integers(0, 30, rows)
    scheduled = pandas.Series(pandas.Timestamp('2016-05-01') + pandas.to_timedelta(rng.integers(0, 48, rows), unit='h'))
    return pandas.DataFrame({
        'Gender': rng.choice(['F', 'M'], rows),
        'ScheduledDay': scheduled.dt.strftime('%Y-%m-%dT%H:%M:%SZ'),
        'AppointmentDay': (scheduled.dt.normalize() + pandas.to_timedelta(days, unit='D')).dt.strftime('%Y-%m-%dT00:00:00Z'),
        'Age': rng.integers(18, 80, rows),
        'SMS_received': rng.integers(0, 2, rows),
        'Hipertension': rng.integers(0, 2, rows),
        'Diabetes': rng.integers(0, 2, rows),
        'No-show': numpy.where(days * 2 + rng.integers(0, 30, rows) >= 35, 'Yes', 'No'),
    })


def diabetes_csv_frame(rows):
    rng = numpy.random.default_rng(2)
    glucose = rng.integers(70, 200, rows)
    bmi = rng.uniform(18, 50, rows)
    score = (glucose - 120) / 30 + (bmi - 30) / 8 + rng.normal(0, 1, rows)
    return pandas.DataFrame({
        'Pregnancies': rng.integers(0, 9, rows),
        'Glucose': glucose,
        'BloodPressure': rng.integers(50, 110, rows),
        'SkinThickness': rng.integers(0, 50, rows),
        'Insulin': rng.integers(0, 300, rows),
        'BMI': bmi.round(1),
        'DiabetesPedigreeFunction': rng.uniform(0.1, 2.0, rows).round(3),
        'Age': rng.integers(21, 70, rows),
        'Outcome': (score > numpy.median(score)).astype(int),
    })


def heart_csv_frame(rows):
    rng = numpy.random.default_rng(3)
    age = rng.integers(30, 75, rows)
    thalach = rng.integers(90, 190, rows)
    oldpeak = rng.uniform(0, 5, rows).round(1)
    score = (age - 54) / 9 - (thalach - 150) / 23 + oldpeak + rng.normal(0, 1.5, rows)
    return pandas.DataFrame({
        'age': age,
        'sex': rng.integers(0, 2, rows),
        'cp': rng.integers(0, 4, rows),
        'trestbps': rng.integers(100, 180, rows),
        'chol': rng.integers(150, 350, rows),
        'fbs': rng.integers(0, 2, rows),
        'restecg': rng.integers(0, 3, rows),
        'thalach': thalach,
        'exang': rng.integers(0, 2, rows),
        'oldpeak': oldpeak,
        'slope': rng.integers(0, 3, rows),
        'ca': rng.integers(0, 4, rows),
        'thal': rng.integers(1, 4, rows),
        'target': (score > numpy.median(score)).astype(int),
    })


class RiskLevelTests(SimpleTestCase):
    def test_probability_below_30_percent_is_low(self):
        self.assertEqual(
            risk.risk_level(0.29),
            {'level': 'low', 'label': 'Past xavf', 'badge_class': 'badge-success', 'percentage': '29.0%'},
        )

    def test_probability_of_30_percent_is_mid(self):
        self.assertEqual(
            risk.risk_level(0.3),
            {'level': 'mid', 'label': "O'rta xavf", 'badge_class': 'badge-warning', 'percentage': '30.0%'},
        )

    def test_probability_below_70_percent_is_mid(self):
        self.assertEqual(
            risk.risk_level(0.69),
            {'level': 'mid', 'label': "O'rta xavf", 'badge_class': 'badge-warning', 'percentage': '69.0%'},
        )

    def test_probability_of_70_percent_is_high(self):
        self.assertEqual(
            risk.risk_level(0.7),
            {'level': 'high', 'label': 'Yuqori xavf', 'badge_class': 'badge-danger', 'percentage': '70.0%'},
        )


class ArtifactTests(SimpleTestCase):
    def setUp(self):
        self.artifact_dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.artifact_dir, ignore_errors=True)
        patcher = mock.patch.object(risk, 'ARTIFACT_DIR', self.artifact_dir)
        patcher.start()
        self.addCleanup(patcher.stop)
        RecordingPipeline.samples.clear()

    def save_artifact(self, name, features, sklearn_version=sklearn.__version__, numpy_version=numpy.__version__):
        artifact = {'pipeline': RecordingPipeline(), 'features': list(features), 'sklearn': sklearn_version, 'numpy': numpy_version}
        joblib.dump(artifact, self.artifact_dir / f'{name}.joblib')

    def test_predictions_are_none_without_artifacts(self):
        self.assertIsNone(risk.predict_noshow({}))
        self.assertIsNone(risk.predict_diabetes({}))
        self.assertIsNone(risk.predict_heart({}))

    def test_is_ready_is_false_without_artifacts(self):
        self.assertFalse(risk.is_ready())

    def test_is_ready_is_true_with_every_artifact(self):
        for name in MODEL_NAMES:
            self.save_artifact(name, ('Age',))
        self.assertTrue(risk.is_ready())

    def test_is_ready_needs_every_artifact(self):
        self.save_artifact('noshow', ('Age',))
        self.save_artifact('diabetes', ('Age',))
        self.assertFalse(risk.is_ready())

    def test_damaged_artifact_is_unavailable(self):
        path = self.artifact_dir / 'noshow.joblib'
        for damaged in (b'', b'\x80\x05\x95', b'not a model'):
            path.write_bytes(damaged)
            self.assertIsNone(risk.predict_noshow({}))

    def test_artifact_from_another_sklearn_version_is_unavailable(self):
        self.save_artifact('diabetes', ('Age',), sklearn_version='0.0')
        self.assertIsNone(risk.predict_diabetes({}))
        self.assertFalse(risk.is_ready())

    def test_artifact_from_another_numpy_version_is_unavailable(self):
        self.save_artifact('heart', ('age',), numpy_version='0.0')
        self.assertIsNone(risk.predict_heart({}))
        self.assertFalse(risk.is_ready())

    def test_artifact_without_a_pipeline_is_unavailable(self):
        artifact = {'features': ['age'], 'sklearn': sklearn.__version__, 'numpy': numpy.__version__}
        joblib.dump(artifact, self.artifact_dir / 'heart.joblib')
        self.assertIsNone(risk.predict_heart({}))

    def test_artifact_file_is_read_once(self):
        self.save_artifact('noshow', ('Age',))
        with mock.patch.object(joblib, 'load', wraps=joblib.load) as load:
            risk.predict_noshow({'yosh': 40})
            risk.predict_noshow({'yosh': 50})
        self.assertEqual(load.call_count, 1)

    def test_artifact_written_after_a_missing_one_is_used(self):
        self.assertIsNone(risk.predict_diabetes({}))
        self.save_artifact('diabetes', ('Age',))
        self.assertEqual(risk.predict_diabetes({'yosh': 40}), 0.25)

    def test_noshow_input_follows_the_artifact_feature_order(self):
        self.save_artifact('noshow', ('days_ahead', 'Age', 'SMS_received', 'Gender', 'Diabetes', 'Hipertension'))
        probability = risk.predict_noshow({
            'yosh': 62, 'jins': 'E', 'kunlar_farqi': 4, 'sms_yuborildi': True, 'gipertoniya': True, 'qand_kasalligi': False,
        })
        numpy.testing.assert_array_equal(RecordingPipeline.samples[-1], [[4.0, 62.0, 1.0, 1.0, 0.0, 1.0]])
        self.assertEqual(probability, 0.25)

    def test_diabetes_input_follows_the_artifact_feature_order(self):
        self.save_artifact(
            'diabetes',
            ('Age', 'BMI', 'Insulin', 'SkinThickness', 'BloodPressure', 'Glucose', 'DiabetesPedigreeFunction', 'Pregnancies'),
        )
        risk.predict_diabetes({
            'pregnancies': 6, 'glucose': 148.0, 'blood_pressure': 72, 'skin_thickness': 35, 'insulin': 130.0, 'bmi': 33.6,
            'diabetes_pedigree': 0.627, 'yosh': 50,
        })
        numpy.testing.assert_array_equal(
            RecordingPipeline.samples[-1], [[50.0, 33.6, 130.0, 35.0, 72.0, 148.0, 0.627, 6.0]]
        )

    def test_heart_input_follows_the_artifact_feature_order(self):
        self.save_artifact(
            'heart',
            ('thal', 'ca', 'oldpeak', 'exang', 'thalach', 'restecg', 'fbs', 'chol', 'trestbps', 'cp', 'sex', 'age', 'slope'),
        )
        risk.predict_heart({
            'yosh': 52, 'jins': 'A', 'chest_pain_type': 2, 'resting_bp': 130, 'cholesterol': 210.0, 'fasting_blood_sugar': True,
            'rest_ecg': 1, 'max_heart_rate': 160, 'exercise_angina': False, 'oldpeak': 1.2, 'slope': 2, 'num_vessels': 1, 'thal': 3,
        })
        numpy.testing.assert_array_equal(
            RecordingPipeline.samples[-1],
            [[3.0, 1.0, 1.2, 0.0, 160.0, 1.0, 1.0, 210.0, 130.0, 2.0, 0.0, 52.0, 2.0]],
        )

    def test_missing_input_values_are_passed_as_nan(self):
        self.save_artifact('heart', ('age', 'sex', 'ca', 'slope'))
        risk.predict_heart({'yosh': 52, 'jins': None, 'num_vessels': None})
        sample = RecordingPipeline.samples[-1]
        numpy.testing.assert_array_equal(sample, [[52.0, numpy.nan, numpy.nan, numpy.nan]])
        self.assertEqual(sample.dtype, numpy.float64)

    def test_unknown_gender_is_passed_as_nan(self):
        self.save_artifact('noshow', ('Gender',))
        risk.predict_noshow({'jins': 'Erkak'})
        numpy.testing.assert_array_equal(RecordingPipeline.samples[-1], [[numpy.nan]])


class PrepareNoshowTests(SimpleTestCase):
    def setUp(self):
        self.frame = pandas.DataFrame({
            'Gender': ['F', 'M', 'F', 'M'],
            'ScheduledDay': ['2016-05-02T18:30:00Z', '2016-05-01T09:00:00Z', '2016-05-10T08:00:00Z', '2016-05-03T12:00:00Z'],
            'AppointmentDay': ['2016-05-02T00:00:00Z', '2016-05-09T00:00:00Z', '2016-05-09T00:00:00Z', '2016-05-03T00:00:00Z'],
            'Age': [62, -1, 30, 45],
            'SMS_received': [0, 1, 1, 0],
            'Hipertension': [1, 0, 0, 1],
            'Diabetes': [0, 0, 1, 0],
            'No-show': ['No', 'Yes', 'No', 'Yes'],
        })
        self.prepared = training.prepare_noshow(self.frame)

    def test_days_are_counted_between_calendar_dates(self):
        self.assertEqual(self.prepared['days_ahead'].tolist(), [0, 8, 0])

    def test_appointment_booked_after_its_day_is_dropped(self):
        self.assertEqual(self.prepared['AppointmentDay'].str[:10].tolist(), ['2016-05-02', '2016-05-09', '2016-05-03'])

    def test_negative_age_is_missing(self):
        self.assertTrue(numpy.isnan(self.prepared.loc[1, 'Age']))

    def test_categories_are_encoded_as_numbers(self):
        self.assertEqual(self.prepared['Gender'].tolist(), [0, 1, 1])
        self.assertEqual(self.prepared['No-show'].tolist(), [0, 1, 1])
        self.assertEqual(self.prepared['SMS_received'].tolist(), [0, 1, 0])

    def test_source_frame_is_left_unchanged(self):
        self.assertEqual(self.frame['Gender'].tolist(), ['F', 'M', 'F', 'M'])
        self.assertEqual(self.frame['No-show'].tolist(), ['No', 'Yes', 'No', 'Yes'])
        self.assertNotIn('days_ahead', self.frame.columns)


class PrepareDiabetesTests(SimpleTestCase):
    def setUp(self):
        self.frame = pandas.DataFrame({
            'Pregnancies': [6, 1],
            'Glucose': [148, 0],
            'BloodPressure': [72, 0],
            'SkinThickness': [0, 29],
            'Insulin': [0, 0],
            'BMI': [33.6, 0.0],
            'DiabetesPedigreeFunction': [0.627, 0.351],
            'Age': [50, 31],
            'Outcome': [1, 0],
        })
        self.unmeasured = ['Glucose', 'BloodPressure', 'SkinThickness', 'Insulin', 'BMI']
        self.prepared = training.prepare_diabetes(self.frame)

    def test_zero_measurements_are_missing(self):
        self.assertEqual(self.prepared['Glucose'].iloc[0], 148)
        self.assertTrue(numpy.isnan(self.prepared['Glucose'].iloc[1]))
        self.assertTrue(self.prepared.loc[0, ['SkinThickness', 'Insulin']].isna().all())
        self.assertTrue(self.prepared.loc[1, ['Glucose', 'BloodPressure', 'Insulin', 'BMI']].isna().all())

    def test_measured_values_and_pregnancies_stay(self):
        self.assertEqual(self.prepared.loc[1, 'SkinThickness'], 29)
        self.assertEqual(self.prepared.loc[0, ['BloodPressure', 'BMI']].tolist(), [72.0, 33.6])
        self.assertEqual(self.prepared['Pregnancies'].tolist(), [6, 1])
        self.assertEqual(self.prepared['Outcome'].tolist(), [1, 0])

    def test_source_frame_is_left_unchanged(self):
        self.assertEqual(self.frame[self.unmeasured].iloc[1].tolist(), [0, 0, 29, 0, 0.0])


class PrepareHeartTests(SimpleTestCase):
    def test_duplicate_rows_are_dropped(self):
        row = {'age': 52, 'sex': 1, 'cp': 0, 'trestbps': 125, 'chol': 212, 'fbs': 0, 'restecg': 1, 'thalach': 168,
               'exang': 0, 'oldpeak': 1.0, 'slope': 2, 'ca': 2, 'thal': 3, 'target': 0}
        other = {**row, 'age': 53, 'target': 1}
        frame = pandas.DataFrame([row, row, other])
        prepared = training.prepare_heart(frame)
        self.assertEqual(len(prepared), 2)
        self.assertEqual(prepared['target'].tolist(), [0, 1])
        self.assertEqual(len(frame), 3)


class TrainModelsCommandTests(SimpleTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.root = Path(tempfile.mkdtemp())
        cls.addClassCleanup(shutil.rmtree, cls.root, ignore_errors=True)
        dataset_dir = cls.root / 'datasets'
        write_csv(dataset_dir / 'noshowappointments.csv', noshow_csv_frame(240))
        write_csv(dataset_dir / 'diabetes.csv', diabetes_csv_frame(240))
        write_csv(dataset_dir / 'heart.csv', heart_csv_frame(240))
        cls.artifact_dir = cls.root / 'ml_models' / 'artifacts'
        output = StringIO()
        with override_settings(BASE_DIR=cls.root), mock.patch.object(risk, 'ARTIFACT_DIR', cls.artifact_dir):
            call_command('train_models', stdout=output)
        cls.lines = output.getvalue().splitlines()
        cls.artifacts = {name: joblib.load(cls.artifact_dir / f'{name}.joblib') for name in MODEL_NAMES}

    def setUp(self):
        patcher = mock.patch.object(risk, 'ARTIFACT_DIR', self.artifact_dir)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_prints_one_line_per_model(self):
        self.assertEqual(len(self.lines), 3)
        for name, line in zip(MODEL_NAMES, self.lines):
            self.assertRegex(line, rf'^{name} rows=\d+ auc=[0-9.]+ brier=[0-9.]+ ml_models/artifacts/{name}\.joblib$')

    def test_artifact_holds_a_calibrated_pipeline(self):
        for artifact in self.artifacts.values():
            steps = dict(artifact['pipeline'].steps)
            self.assertEqual([name for name, _ in artifact['pipeline'].steps], ['imputer', 'scaler', 'classifier'])
            self.assertEqual(steps['imputer'].strategy, 'median')
            self.assertIsInstance(steps['scaler'], StandardScaler)
            calibrated = steps['classifier']
            self.assertIsInstance(calibrated, CalibratedClassifierCV)
            self.assertEqual((calibrated.method, calibrated.cv), ('sigmoid', 5))

    def test_artifact_records_versions_features_and_scores(self):
        for name, artifact in self.artifacts.items():
            self.assertEqual(sorted(artifact), ARTIFACT_KEYS)
            self.assertEqual(artifact['features'], training.DATASETS[name]['features'])
            self.assertEqual(artifact['sklearn'], sklearn.__version__)
            self.assertEqual(artifact['numpy'], numpy.__version__)
            self.assertEqual(artifact['rows'], 192)
            self.assertTrue(0 <= artifact['auc'] <= 1)
            self.assertTrue(0 <= artifact['brier'] <= 1)
            self.assertIsInstance(artifact['trained_at'], str)
            datetime.fromisoformat(artifact['trained_at'])

    def test_input_names_match_the_trained_features(self):
        columns = {'noshow': risk.NOSHOW_COLUMNS, 'diabetes': risk.DIABETES_COLUMNS, 'heart': risk.HEART_COLUMNS}
        for name, table in columns.items():
            self.assertEqual(set(table.values()), set(self.artifacts[name]['features']))
            self.assertEqual(len(table), len(self.artifacts[name]['features']))

    def test_models_learned_from_the_data(self):
        for artifact in self.artifacts.values():
            self.assertGreater(artifact['auc'], 0.75)

    def test_predictions_come_from_the_trained_models(self):
        self.assertTrue(risk.is_ready())
        predictions = (
            risk.predict_noshow({
                'yosh': 40, 'jins': 'A', 'kunlar_farqi': 25, 'sms_yuborildi': False, 'gipertoniya': False, 'qand_kasalligi': False,
            }),
            risk.predict_diabetes({
                'pregnancies': 2, 'glucose': 150.0, 'blood_pressure': 70, 'skin_thickness': None, 'insulin': None, 'bmi': 31.0,
                'diabetes_pedigree': 0.4, 'yosh': 45,
            }),
            risk.predict_heart({
                'yosh': 60, 'jins': 'E', 'chest_pain_type': 2, 'resting_bp': 140, 'cholesterol': 260.0, 'fasting_blood_sugar': True,
                'rest_ecg': 1, 'max_heart_rate': 120, 'exercise_angina': True, 'oldpeak': 2.5, 'slope': 1, 'num_vessels': 2, 'thal': 2,
            }),
        )
        for probability in predictions:
            self.assertIsInstance(probability, float)
            self.assertGreaterEqual(probability, 0.0)
            self.assertLessEqual(probability, 1.0)
