from django.conf import settings
from django.core.management.base import BaseCommand

from ml_models import risk, training


class Command(BaseCommand):
    help = 'Trains the noshow, diabetes and heart risk models from the CSV files in datasets/'

    def handle(self, *args, **options):
        for name, dataset in training.DATASETS.items():
            frame = training.load_dataset(name, settings.BASE_DIR / 'datasets' / dataset['file'])
            artifact = training.fit_model(frame, dataset['features'], dataset['target'])
            path = training.save_artifact(artifact, risk.ARTIFACT_DIR / f'{name}.joblib')
            self.stdout.write(
                f"{name} rows={artifact['rows']} auc={artifact['auc']:.3f} brier={artifact['brier']:.3f} "
                f"{path.relative_to(settings.BASE_DIR)}"
            )
