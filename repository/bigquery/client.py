import pandas as pd

from config import config
from submodule.bigquery import bigquery_gbq


class Client:
    _CREDENTIAL = None

    _DATA_PROJECT = config.bigquery_data_project
    _FEATURE_DATASET = config.bigquery_ai_feature_dataset
    _GAME_CODE_DICT = 'game_code_dict_v2'
    _WAGER_VIEW = 'Wager_View'
    _BET_INFO_BY_LOBBY_VIEW = 'bet_info_by_lobby_data_view'
    _CASH_ENTRY_VIEW = 'Cash_Entry_View'
    _BET_ACTUAL_DATA = 'bet_actual_data'
    _BET_ACTUAL_VIEW = 'bet_actual_data_view'
    _CASH_BALANCE_DATA = 'cash_balance_data'
    _CASH_BALANCE_VIEW = 'cash_balance_data_view'
    _PROMOTION_PREMIUM_DATA = 'promotion_premium_data'
    _PROMOTION_PREMIUM_VIEW = 'promotion_premium_data_view'
    _BET_INFO_BY_BITE_DATA = 'bet_info_by_bite_data'
    _BET_INFO_BY_BITE_VIEW = 'bet_info_by_bite_data_view'
    _TWO_SIDE_VIEW = 'two_side_view'

    _OUTPUT_DATASET = config.bigquery_ai_output_dataset

    _RISK_USER_FEATURE_DATA = 'ai_risk_user_data'
    _RISK_USER_FEATURE_VIEW = 'ai_risk_user_data_view'
    _USER_LOSS_FEATURE_DATA = 'ai_user_loss_data'
    _USER_LOSS_FEATURE_VIEW = 'ai_user_loss_data_view'

    _USER_LOYALTY_LOBBY_GROUP_BET_DATA = 'ai_user_loyalty_lobby_group_bet_data'
    _USER_LOYALTY_LOBBY_GROUP_BET_VIEW = 'ai_user_loyalty_lobby_group_bet_data_view'
    _USER_LOYALTY_BET_DATA = 'ai_user_loyalty_bet_data'
    _USER_LOYALTY_BET_VIEW = 'ai_user_loyalty_bet_data_view'
    _USER_LOYALTY_DEPOSIT_DATA = 'ai_user_loyalty_deposit_data'
    _USER_LOYALTY_DEPOSIT_VIEW = 'ai_user_loyalty_deposit_data_view'
    _USER_LOYALTY_ACTIVE_DATA = 'ai_user_loyalty_active_data'
    _USER_LOYALTY_ACTIVE_VIEW = 'ai_user_loyalty_active_data_view'

    _USER_LOSS_LABEL_DATA = 'ai_user_loss_label'
    _USER_LOSS_LABEL_VIEW = 'ai_user_loss_label_view'
    _USER_LOYALTY_LABEL_DATA = 'ai_user_loyalty_label'
    _USER_LOYALTY_LABEL_VIEW = 'ai_user_loyalty_label_view'
    _MODEL_RESULT_DATA = 'ai_model_predict_data'
    _MODEL_RESULT_VIEW = 'ai_model_predict_data_view'
    _ARBITRAGE_INFO_TABLE = 'ai_arbitrage_user_data'
    _ARBITRAGE_INFO_VIEW = 'ai_arbitrage_user_view'

    _TAG_TASK_TABLE = 'tag_task_info'
    _USER_TAG_ODS_TABLE = 'user_tag_ods_data'

    _USER_FINAL_DATASET = "BBIN_User_final"
    _USER_TABLE = 'user'

    _WAGER_FINAL_DATASET = "BBIN_Wagers_final"
    _lIVE_TABLE = "wagers_PIDWagers3"
    _lIVE_SUB_TABLE = "wagers_sub_PIDWagers3"
    _LOTTERY_TABLE = "wagers_PIDWagers12"
    _CARD_TABLE = "wagers_PIDWagers66"

    _GAME_LIVE_FINAL_DATASET = "GAME_LIVE_final"
    _LIVE_ROUND_INFO = "RoundInfo3_GameDB3"

    _GAME_LOTTERY_FINAL_DATASET = "GAME_LOTTERY_final"
    _LOTTERY_ORDER_table = "pitaya_portal_order"

    _BI_PROJECT = config.bigquery_bi_project
    _SELF_DEFINE_DATASET = "BBIN_Self_Define"
    _SELF_RESULT_FUNCTION = 'bbin_lobby_self_result'

    def __init__(self):
        self._client = bigquery_gbq.Client(self._DATA_PROJECT, self._CREDENTIAL)

    @property
    def feature_dataset(self) -> str:
        return f'{self._DATA_PROJECT}.{self._FEATURE_DATASET}'

    @property
    def game_code_dict_view(self) -> str:
        return f'{self.feature_dataset}.{self._GAME_CODE_DICT}'

    @property
    def wager_view(self) -> str:
        return f'{self.feature_dataset}.{self._WAGER_VIEW}'

    @property
    def bet_info_by_lobby_view(self) -> str:
        return f'{self.feature_dataset}.{self._BET_INFO_BY_LOBBY_VIEW}'

    @property
    def cash_entry_view(self) -> str:
        return f'{self.feature_dataset}.{self._CASH_ENTRY_VIEW}'

    @property
    def bet_actual_data(self) -> str:
        return f'{self.feature_dataset}.{self._BET_ACTUAL_DATA}'

    @property
    def bet_actual_view(self) -> str:
        return f'{self.feature_dataset}.{self._BET_ACTUAL_VIEW}'

    @property
    def cash_balance_data(self) -> str:
        return f'{self.feature_dataset}.{self._CASH_BALANCE_DATA}'

    @property
    def cash_balance_view(self) -> str:
        return f'{self.feature_dataset}.{self._CASH_BALANCE_VIEW}'

    @property
    def promotion_premium_data(self) -> str:
        return f'{self.feature_dataset}.{self._PROMOTION_PREMIUM_DATA}'

    @property
    def promotion_premium_view(self) -> str:
        return f'{self.feature_dataset}.{self._PROMOTION_PREMIUM_VIEW}'

    @property
    def bet_info_by_bite_data(self) -> str:
        return f'{self.feature_dataset}.{self._BET_INFO_BY_BITE_DATA}'

    @property
    def bet_info_by_bite_view(self) -> str:
        return f'{self.feature_dataset}.{self._BET_INFO_BY_BITE_VIEW}'

    @property
    def two_side_view(self) -> str:
        return f'{self.feature_dataset}.{self._TWO_SIDE_VIEW}'

    @property
    def output_dataset(self) -> str:
        return f'{self._DATA_PROJECT}.{self._OUTPUT_DATASET}'

    @property
    def risk_user_feature_data(self) -> str:
        return f'{self.output_dataset}.{self._RISK_USER_FEATURE_DATA}'

    @property
    def risk_user_feature_view(self) -> str:
        return f'{self.output_dataset}.{self._RISK_USER_FEATURE_VIEW}'

    @property
    def user_loyalty_lobby_group_bet_data(self) -> str:
        return f'{self.output_dataset}.{self._USER_LOYALTY_LOBBY_GROUP_BET_DATA}'

    @property
    def user_loyalty_lobby_group_bet_view(self) -> str:
        return f'{self.output_dataset}.{self._USER_LOYALTY_LOBBY_GROUP_BET_VIEW}'

    @property
    def user_loyalty_bet_data(self) -> str:
        return f'{self.output_dataset}.{self._USER_LOYALTY_BET_DATA}'

    @property
    def user_loyalty_bet_view(self) -> str:
        return f'{self.output_dataset}.{self._USER_LOYALTY_BET_VIEW}'

    @property
    def user_loyalty_deposit_data(self) -> str:
        return f'{self.output_dataset}.{self._USER_LOYALTY_DEPOSIT_DATA}'

    @property
    def user_loyalty_deposit_view(self) -> str:
        return f'{self.output_dataset}.{self._USER_LOYALTY_DEPOSIT_VIEW}'

    @property
    def user_loyalty_active_data(self) -> str:
        return f'{self.output_dataset}.{self._USER_LOYALTY_ACTIVE_DATA}'

    @property
    def user_loyalty_active_view(self) -> str:
        return f'{self.output_dataset}.{self._USER_LOYALTY_ACTIVE_VIEW}'

    @property
    def user_loss_label_data(self) -> str:
        return f'{self.output_dataset}.{self._USER_LOSS_LABEL_DATA}'

    @property
    def user_loss_label_view(self) -> str:
        return f'{self.output_dataset}.{self._USER_LOSS_LABEL_VIEW}'

    @property
    def user_loyalty_label_data(self) -> str:
        return f'{self.output_dataset}.{self._USER_LOYALTY_LABEL_DATA}'

    @property
    def user_loyalty_label_view(self) -> str:
        return f'{self.output_dataset}.{self._USER_LOYALTY_LABEL_VIEW}'

    @property
    def model_monitor_data(self) -> str:
        return f'{self.output_dataset}.{self._MODEL_RESULT_DATA}'

    @property
    def model_monitor_view(self) -> str:
        return f'{self.output_dataset}.{self._MODEL_RESULT_VIEW}'

    @property
    def tag_task_table(self) -> str:
        return f'{self.output_dataset}.{self._TAG_TASK_TABLE}'

    @property
    def user_tag_ods_table(self) -> str:
        return f'{self.output_dataset}.{self._USER_TAG_ODS_TABLE}'

    @property
    def arbitrage_info_data(self) -> str:
        return f'{self.output_dataset}.{self._ARBITRAGE_INFO_TABLE}'

    @property
    def arbitrage_info_view(self) -> str:
        return f'{self.output_dataset}.{self._ARBITRAGE_INFO_VIEW}'

    @property
    def user_final_dataset(self) -> str:
        return f'{self._DATA_PROJECT}.{self._USER_FINAL_DATASET}'

    @property
    def user_table(self) -> str:
        return f'{self.user_final_dataset}.{self._USER_TABLE}'

    @property
    def wager_final_dataset(self) -> str:
        return f'{self._DATA_PROJECT}.{self._WAGER_FINAL_DATASET}'

    @property
    def card_table(self) -> str:
        return f'{self.wager_final_dataset}.{self._CARD_TABLE}'

    @property
    def live_table(self) -> str:
        return f'{self.wager_final_dataset}.{self._lIVE_TABLE}'

    @property
    def live_sub_table(self) -> str:
        return f'{self.wager_final_dataset}.{self._lIVE_SUB_TABLE}'

    @property
    def lottery_table(self) -> str:
        return f'{self.wager_final_dataset}.{self._LOTTERY_TABLE}'

    @property
    def game_live_final_dataset(self) -> str:
        return f'{self._DATA_PROJECT}.{self._GAME_LIVE_FINAL_DATASET}'

    @property
    def live_round_info_table(self) -> str:
        return f'{self.game_live_final_dataset}.{self._LIVE_ROUND_INFO}'

    @property
    def game_lottery_final_dataset(self) -> str:
        return f'{self._DATA_PROJECT}.{self._GAME_LOTTERY_FINAL_DATASET}'

    @property
    def lottery_order_table(self) -> str:
        return f'{self.game_lottery_final_dataset}.{self._LOTTERY_ORDER_table}'

    @property
    def bi_self_define_dataset(self) -> str:
        return f'{self._BI_PROJECT}.{self._SELF_DEFINE_DATASET}'

    @property
    def self_result_function(self) -> str:
        return f'{self.bi_self_define_dataset}.{self._SELF_RESULT_FUNCTION}'

    def get(self, query: str) -> pd.DataFrame:
        return self._client.get(query)

    def execute_dml_operation(self, operation: str) -> None:
        self._client.execute_dml_operation(operation)

    def insert_df_data(self, table_name: str, df: pd.DataFrame) -> None:
        self._client.insert(table_name, df)
