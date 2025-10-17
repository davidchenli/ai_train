import pandas as pd
from datetime import date

from .client import Client


class Train(Client):

    def __init__(self):
        super().__init__()

    def get_user_loyalty_feature(self, start_date: date, end_date: date, hall_id: int) -> pd.DataFrame:
        hall_condition = f'bet.hall_id = {hall_id} AND dep.hall_id = {hall_id}' if pd.notnull(hall_id) else f'True'
        query = f'''            
               SELECT 
                   bet.hall_id, 
                   bet.user_id,
                   bet.data_date, 
                   bet.lobby_group, 
                   bet.MA3_valid_bet, 
                   bet.MA7_valid_bet, 
                   bet.MA14_valid_bet, 
                   bet.MA28_valid_bet,
                   SAFE_DIVIDE(IFNULL(bet.MA3_valid_bet,0),SUM(IFNULL(bet.MA3_valid_bet,0)) over (partition by bet.hall_id, bet.lobby_group)) AS MA3_valid_bet_ratio,
                   SAFE_DIVIDE(IFNULL(bet.MA7_valid_bet,0),SUM(IFNULL(bet.MA7_valid_bet,0)) over (partition by bet.hall_id, bet.lobby_group)) AS MA7_valid_bet_ratio,
                   SAFE_DIVIDE(IFNULL(bet.MA14_valid_bet,0),SUM(IFNULL(bet.MA14_valid_bet,0)) over (partition by bet.hall_id, bet.lobby_group)) AS MA14_valid_bet_ratio,
                   SAFE_DIVIDE(IFNULL(bet.MA28_valid_bet,0),SUM(IFNULL(bet.MA28_valid_bet,0)) over (partition by bet.hall_id, bet.lobby_group)) AS MA28_valid_bet_ratio,
                   bet.MA3_growth_rate_valid_bet, 
                   bet.MA7_growth_rate_valid_bet, 
                   bet.MA14_growth_rate_valid_bet, 
                   bet.MA28_growth_rate_valid_bet, 
                   SAFE_DIVIDE(IFNULL(dep.MA3_deposit_amount,0),SUM(IFNULL(dep.MA3_deposit_amount,0)) over (partition by bet.hall_id, bet.lobby_group)) AS MA3_deposit_amount_ratio,
                   SAFE_DIVIDE(IFNULL(dep.MA7_deposit_amount,0),SUM(IFNULL(dep.MA7_deposit_amount,0)) over (partition by bet.hall_id, bet.lobby_group)) AS MA7_deposit_amount_ratio,
                   SAFE_DIVIDE(IFNULL(dep.MA28_deposit_amount,0),SUM(IFNULL(dep.MA28_deposit_amount,0)) over (partition by bet.hall_id, bet.lobby_group)) AS  MA28_deposit_amount_ratio, 
                   IFNULL(dep.MA3_growth_rate_deposit_amount,0) AS MA3_growth_rate_deposit_amount, 
                   IFNULL(dep.MA7_growth_rate_deposit_amount,0) AS MA7_growth_rate_deposit_amount, 
                   IFNULL(dep.MA28_growth_rate_deposit_amount,0) AS MA28_growth_rate_deposit_amount
               FROM {self.user_loyalty_lobby_group_bet_view} bet
               LEFT JOIN {self.user_loyalty_deposit_view} dep
               ON bet.hall_id = dep.hall_id
                   AND  bet.user_id = dep.user_id
                   AND bet.data_date = dep.data_date
               WHERE {hall_condition}
                AND dep.data_date BETWEEN "{start_date}" AND  "{end_date}"
                AND bet.data_date BETWEEN "{start_date}" AND  "{end_date}"'''
        return self.get(query)

    def get_user_loss_feature(self, data_date: date, hall_id: int, days=30) -> pd.DataFrame:
        hall_condition = f'hall_id = {hall_id}' if pd.notnull(hall_id) else f'True'
        query = f"""
        WITH bet AS ( 
            SELECT 
                hall_id, 
                user_id, 
                MA3_valid_bet,  
                MA3_payoff, 
                MA3_growth_rate_valid_bet,
                MA3_growth_rate_payoff,
                MA7_valid_bet,  
                MA7_payoff, 
                MA7_growth_rate_valid_bet,
                MA7_growth_rate_payoff,
                MA28_valid_bet,  
                MA28_payoff, 
                MA28_growth_rate_valid_bet,
                MA28_growth_rate_payoff,
                acc_valid_bet,  
                acc_payoff, 
                acc_MA3_valid_bet, 
                acc_MA7_valid_bet, 
                acc_MA28_valid_bet, 
                acc_MA3_payoff, 
                acc_MA7_payoff, 
                acc_MA28_payoff, 
                acc_MA3_growth_rate_valid_bet, 
                acc_MA7_growth_rate_valid_bet, 
                acc_MA28_growth_rate_valid_bet,
                acc_MA3_growth_rate_payoff, 
                acc_MA7_growth_rate_payoff, 
                acc_MA28_growth_rate_payoff
            FROM {self.user_loyalty_bet_view}
            WHERE data_date = '{data_date}'
             AND {hall_condition}),

        deposit AS (
            SELECT 
                hall_id, 
                user_id, 
                MA3_deposit_amount, 
                MA3_growth_rate_deposit_amount,
                MA7_deposit_amount, 
                MA7_growth_rate_deposit_amount,
                MA28_deposit_amount, 
                MA28_growth_rate_deposit_amount,
                acc_deposit_amount,
                acc_MA3_deposit_amount, 
                acc_MA7_deposit_amount, 
                acc_MA28_deposit_amount,
                acc_MA3_growth_rate_deposit_amount, 
                acc_MA7_growth_rate_deposit_amount, 
                acc_MA28_growth_rate_deposit_amount
                FROM {self.user_loyalty_deposit_view}
            WHERE data_date = '{data_date}'
             AND {hall_condition}),

        active AS (
            SELECT 
                hall_id, 
                user_id,
                DATE_DIFF(DATE('{data_date}'), early_activity_date, DAY)+1 AS div_days
            FROM (
                SELECT 
                    lead(hall_id) over (PARTITION BY hall_id, user_id order by data_date) AS lead_number,
                    hall_id, 
                    user_id,
                    early_activity_date
                FROM {self.user_loyalty_active_view}
                WHERE data_date between DATE_SUB('{data_date}', INTERVAL {days} DAY) AND '{data_date}')
            WHERE lead_number is null),

        feature AS (
            SELECT 
                IFNULL(bet.hall_id, deposit.hall_id) AS hall_id,
                IFNULL(bet.user_id, deposit.user_id) AS user_id,
                *EXCEPT(hall_id, user_id)
            FROM bet
            FULL OUTER JOIN deposit
            ON bet.hall_id = deposit.hall_id
             AND bet.user_id = deposit.user_id),

        feature_data AS (
            SELECT  
                active.hall_id,
                active.user_id,
                IFNULL(MA3_valid_bet,0) AS MA3_valid_bet,  
                IFNULL(MA3_payoff,0) AS MA3_payoff,  
                IFNULL(MA3_deposit_amount,0) AS MA3_deposit_amount, 
                IFNULL(MA7_valid_bet,0)  AS MA7_valid_bet,
                IFNULL(MA7_payoff,0) AS MA7_payoff, 
                IFNULL(MA7_deposit_amount,0) AS MA7_deposit_amount, 
                IFNULL(MA28_valid_bet,0) AS MA28_valid_bet,  
                IFNULL(MA28_payoff,0) AS MA28_payoff, 
                IFNULL(MA28_deposit_amount,0) AS MA28_deposit_amount, 
                IFNULL(MA3_growth_rate_valid_bet, 0) AS MA3_growth_rate_valid_bet,
                IFNULL(MA3_growth_rate_payoff, 0) AS MA3_growth_rate_payoff,
                IFNULL(MA3_growth_rate_deposit_amount,0) AS MA3_growth_rate_deposit_amount,
                IFNULL(MA7_growth_rate_valid_bet,0) AS MA7_growth_rate_valid_bet,
                IFNULL(MA7_growth_rate_payoff,0) AS MA7_growth_rate_payoff,
                IFNULL(MA7_growth_rate_deposit_amount,0) AS MA7_growth_rate_deposit_amount,
                IFNULL(MA28_growth_rate_valid_bet,0) AS MA28_growth_rate_valid_bet,
                IFNULL(MA28_growth_rate_payoff,0) AS MA28_growth_rate_payoff,
                IFNULL(MA28_growth_rate_deposit_amount,0) AS MA28_growth_rate_deposit_amount,
                IFNULL(SAFE_DIVIDE(acc_MA3_valid_bet, div_days),0) AS acc_MA3_valid_bet, 
                IFNULL(SAFE_DIVIDE(acc_MA3_payoff, div_days),0) AS acc_MA3_payoff, 
                IFNULL(SAFE_DIVIDE(acc_MA3_deposit_amount, div_days),0) AS acc_MA3_deposit_amount, 
                IFNULL(SAFE_DIVIDE(acc_MA3_growth_rate_valid_bet, div_days),0) AS acc_MA3_growth_rate_valid_bet, 
                IFNULL(SAFE_DIVIDE(acc_MA3_growth_rate_payoff, div_days),0) AS acc_MA3_growth_rate_payoff, 
                IFNULL(SAFE_DIVIDE(acc_MA3_growth_rate_deposit_amount, div_days),0) AS acc_MA3_growth_rate_deposit_amount, 
                IFNULL(SAFE_DIVIDE(acc_MA7_valid_bet, div_days),0) AS acc_MA7_valid_bet, 
                IFNULL(SAFE_DIVIDE(acc_MA7_payoff, div_days),0) AS acc_MA7_payoff, 
                IFNULL(SAFE_DIVIDE(acc_MA7_deposit_amount, div_days),0) AS acc_MA7_deposit_amount, 
                IFNULL(SAFE_DIVIDE(acc_MA7_growth_rate_valid_bet, div_days),0) AS acc_MA7_growth_rate_valid_bet, 
                IFNULL(SAFE_DIVIDE(acc_MA7_growth_rate_payoff, div_days),0) AS acc_MA7_growth_rate_payoff, 
                IFNULL(SAFE_DIVIDE(acc_MA7_growth_rate_deposit_amount, div_days),0) AS acc_MA7_growth_rate_deposit_amount, 
                IFNULL(SAFE_DIVIDE(acc_MA28_valid_bet, div_days),0) AS acc_MA28_valid_bet, 
                IFNULL(SAFE_DIVIDE(acc_MA28_payoff, div_days),0) AS acc_MA28_payoff, 
                IFNULL(SAFE_DIVIDE(acc_MA28_deposit_amount, div_days),0) AS acc_MA28_deposit_amount, 
                IFNULL(SAFE_DIVIDE(acc_MA28_growth_rate_valid_bet, div_days),0) AS acc_MA28_growth_rate_valid_bet, 
                IFNULL(SAFE_DIVIDE(acc_MA28_growth_rate_payoff, div_days),0) AS acc_MA28_growth_rate_payoff, 
                IFNULL(SAFE_DIVIDE(acc_MA28_growth_rate_deposit_amount, div_days),0) AS acc_MA28_growth_rate_deposit_amount 
            FROM feature 
            JOIN active
            ON feature.hall_id = active.hall_id
             AND feature.user_id = active.user_id)

        SELECT 
            hall_id, 
            user_id, 
            ROUND(IFNULL(SAFE_DIVIDE(MA3_valid_bet, acc_MA3_valid_bet), 0), 6) AS MA3_valid_bet,
            ROUND(IFNULL(SAFE_DIVIDE(MA3_payoff, acc_MA3_payoff), 0), 6) AS MA3_payoff, 
            ROUND(IFNULL(SAFE_DIVIDE(MA3_deposit_amount, acc_MA3_deposit_amount), 0), 6) AS MA3_deposit_amount, 
            ROUND(IFNULL(SAFE_DIVIDE(MA3_growth_rate_valid_bet, acc_MA3_growth_rate_valid_bet), 0), 6) AS MA3_growth_rate_valid_bet, 
            ROUND(IFNULL(SAFE_DIVIDE(MA3_growth_rate_payoff, acc_MA3_growth_rate_payoff), 0), 6) AS MA3_growth_rate_payoff, 
            ROUND(IFNULL(SAFE_DIVIDE(MA3_growth_rate_deposit_amount, acc_MA3_growth_rate_deposit_amount), 0), 6) AS MA3_growth_rate_deposit_amount, 
            ROUND(IFNULL(SAFE_DIVIDE(MA7_valid_bet, acc_MA7_valid_bet), 0), 6) AS MA7_valid_bet, 
            ROUND(IFNULL(SAFE_DIVIDE(MA7_payoff, acc_MA7_payoff), 0), 6) AS MA7_payoff, 
            ROUND(IFNULL(SAFE_DIVIDE(MA7_deposit_amount, acc_MA7_deposit_amount), 0), 6) AS MA7_deposit_amount, 
            ROUND(IFNULL(SAFE_DIVIDE(MA7_growth_rate_valid_bet, acc_MA7_growth_rate_valid_bet), 0), 6) AS MA7_growth_rate_valid_bet, 
            ROUND(IFNULL(SAFE_DIVIDE(MA7_growth_rate_payoff, acc_MA7_growth_rate_payoff), 0), 6) AS MA7_growth_rate_payoff, 
            ROUND(IFNULL(SAFE_DIVIDE(MA7_growth_rate_deposit_amount, acc_MA7_growth_rate_deposit_amount), 0), 6) AS MA7_growth_rate_deposit_amount, 
            ROUND(IFNULL(SAFE_DIVIDE(MA28_valid_bet, acc_MA28_valid_bet), 0), 6) AS MA28_valid_bet, 
            ROUND(IFNULL(SAFE_DIVIDE(MA28_payoff, acc_MA28_payoff), 0), 6) AS MA28_payoff, 
            ROUND(IFNULL(SAFE_DIVIDE(MA28_deposit_amount, acc_MA28_deposit_amount), 0), 6) AS MA28_deposit_amount, 
            ROUND(IFNULL(SAFE_DIVIDE(MA28_growth_rate_valid_bet, acc_MA28_growth_rate_valid_bet), 0), 6) AS MA28_growth_rate_valid_bet, 
            ROUND(IFNULL(SAFE_DIVIDE(MA28_growth_rate_payoff, acc_MA28_growth_rate_payoff), 0), 6) AS MA28_growth_rate_payoff, 
            ROUND(IFNULL(SAFE_DIVIDE(MA28_growth_rate_deposit_amount, acc_MA28_growth_rate_deposit_amount), 0), 6) AS MA28_growth_rate_deposit_amount
        FROM feature_data"""
        return self.get(query)

    def get_user_loss_real_label(self, data_date: date, hall_id: int) -> pd.DataFrame:
        hall_condition = f'hall_id = {hall_id}' if pd.notnull(hall_id) else f'True'
        query = f"""
            SELECT
                hall_id, 
                user_id,
                data_date,
                loss_class 
            FROM {self.user_loss_label_view}
            WHERE {hall_condition} 
                AND data_date = '{data_date}' """
        return self.get(query)

    def get_user_vip_real_label(self, start_date: date, end_date: date, hall_id: int) -> pd.DataFrame:
        hall_condition = f'hall_id = {hall_id}' if pd.notnull(hall_id) else f'True'
        query = f'''
            SELECT 
                hall_id, 
                user_id, 
                data_date,
                lobby_group, 
                vip_class
            FROM {self.user_loyalty_label_view}
            WHERE data_date BETWEEN '{start_date}' AND '{end_date}' 
                 AND {hall_condition}'''
        return self.get(query)

    def get_user_health_real_label(self, start_date: date, end_date: date, hall_id: int) -> pd.DataFrame:
        hall_condition = f'hall_id = {hall_id}' if pd.notnull(hall_id) else f'True'
        query = f'''
            SELECT
                hall_id, 
                user_id, 
                data_date,
                lobby_group,  
                heal_class
            FROM {self.user_loyalty_label_view}
            WHERE data_date BETWEEN '{start_date}' AND '{end_date}' 
                AND {hall_condition} '''
        return self.get(query)
