from google.cloud import storage
import pickle


class Storage:
    @staticmethod
    def load_model(bucket_name: str, model_path: str):
        client = storage.Client()
        bucket = client.bucket(bucket_name)
        blob = bucket.blob(f"{model_path}")
        model_bytes = blob.download_as_bytes()
        model = pickle.loads(model_bytes)
        return model

    @staticmethod
    def upload_model(model, bucket_name: str, model_path: str):
        client = storage.Client()
        bucket = client.bucket(bucket_name)
        blob = bucket.blob(model_path)
        model_bytes = pickle.dumps(model)
        blob.upload_from_string(model_bytes)
