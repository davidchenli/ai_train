from abc import ABC

from config import config
from repository.bigquery import Train
from repository.storage import Storage


class SharedModel(ABC):

    def __init__(self):
        self._bigquery = None

    @property
    def bigquery(self):
        if self._bigquery is None:
            self._bigquery = Train()
        return self._bigquery

    @staticmethod
    def load_model(model_name: str):
        model_path = f'{model_name}'
        return Storage.load_model(config.gcs_bucket, model_path)

    @staticmethod
    def upload_model(model, model_name: str):
        model_path = f'{model_name}'
        return Storage.upload_model(model, config.gcs_bucket, model_path)
