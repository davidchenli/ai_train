import json
import pytz
from enum import StrEnum

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class ENV(StrEnum):
    LOCAL = 'local'
    RD = 'qa'
    DEV = 'dev'
    STAGING = 'staging'
    PROD = 'prod'


class Config(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

    env: ENV
    bigquery_data_project: str = Field(min_length=1)
    bigquery_bi_project: str = Field(min_length=1)
    gcs_bucket: str = Field(min_length=1)

    bigquery_ai_feature_dataset: str = "TECH_AI_Feature"
    bigquery_ai_output_dataset: str = "TECH_AI_Output"
    timezone: int = -4

    @property
    def current_timezone(self):
        return pytz.FixedOffset(self.timezone * 60)


config = Config()

if __name__ == '__main__':
    result = config.model_dump(
        mode='json',
    )
    print(json.dumps(result, indent=2))
