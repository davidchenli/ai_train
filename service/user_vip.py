import pandas as pd
import matplotlib.pyplot as plt
from datetime import date, datetime, timedelta

import xgboost as xgb
from sklearn.metrics import confusion_matrix, classification_report
from sklearn.model_selection import train_test_split, RandomizedSearchCV
from sklearn.metrics import log_loss, roc_auc_score

from .shared_model import SharedModel


class UserVIPTrain(SharedModel):
    MODEL_NAME = "user_vip"

    def __init__(self):
        super().__init__()

    def execute(self):
        hall_id = 6
        start_date = datetime(2025, 7, 1).date()
        end_date = datetime(2025, 9, 14).date()

        check_date = end_date + timedelta(days=30)

        feature_df = self.generate_feature_data(start_date, end_date, hall_id)
        label_df = self.generate_label_data(start_date, check_date, hall_id)
        train_data = feature_df.merge(label_df)

        train_data["lobby_group"] = train_data["lobby_group"].astype("category")
        X_res = train_data[['lobby_group', 'MA3_valid_bet',
                            'MA7_valid_bet', 'MA14_valid_bet', 'MA28_valid_bet',
                            'MA3_valid_bet_ratio', 'MA7_valid_bet_ratio', 'MA14_valid_bet_ratio',
                            'MA28_valid_bet_ratio', 'MA3_growth_rate_valid_bet',
                            'MA7_growth_rate_valid_bet', 'MA14_growth_rate_valid_bet',
                            'MA28_growth_rate_valid_bet', 'MA3_deposit_amount_ratio',
                            'MA7_deposit_amount_ratio', 'MA28_deposit_amount_ratio',
                            'MA3_growth_rate_deposit_amount', 'MA7_growth_rate_deposit_amount',
                            'MA28_growth_rate_deposit_amount']]
        y_res = train_data["label"]

        x_train, x_test, y_train, y_test = train_test_split(X_res, y_res, test_size=0.2, random_state=42,
                                                            stratify=y_res)

        best_model = self.tune_hyperparameters(x_train, y_train, x_test, y_test)
        self.model_evaluate(best_model, x_test, y_test)
        self.output_model(X_res, y_res, best_model)

    def generate_feature_data(self, start_date: date, end_date: date, hall_id: int):
        feature_df = self.bigquery.get_user_loyalty_feature(start_date, end_date, hall_id)
        return feature_df

    def generate_label_data(self, start_date: date, check_date: date, hall_id: int):
        label_df = self.bigquery.get_user_vip_real_label(start_date, check_date, hall_id)
        label_df = label_df.groupby(["hall_id", "user_id", "lobby_group"], group_keys=False).apply(self.create_label)

        columns = ["hall_id", "user_id", "lobby_group", "data_date", "label"]
        return label_df[columns]

    def tune_hyperparameters(self, x_train: pd.DataFrame, y_train: pd.DataFrame, x_test: pd.DataFrame,
                             y_test: pd.DataFrame):
        model = self.get_model()
        param_dist = {
            'max_depth': [3, 5, 7, 9],
            'learning_rate': [0.01, 0.03, 0.05, 0.1],
            'subsample': [0.6, 0.8, 1.0],
            'colsample_bytree': [0.6, 0.8, 1.0],
            'min_child_weight': [1, 2, 3, 5],
            'n_estimators': [100, 300, 500, 800],
            'gamma': [0, 0.1, 0.3, 0.5],
            'reg_lambda': [1, 2, 3, 5]
        }
        random_search = RandomizedSearchCV(
            estimator=model,
            param_distributions=param_dist,
            scoring='roc_auc',
            n_iter=25,
            cv=3,
            verbose=2,
            random_state=42,
            n_jobs=-1
        )

        random_search.fit(x_train, y_train,
                          eval_set=[(x_train, y_train), (x_test, y_test)],
                          eval_metric="auc",
                          early_stopping_rounds=20,
                          verbose=False)
        print("\n🎯 最佳參數:", random_search.best_params_)
        print("📈 最佳 AUC:", random_search.best_score_)

        return random_search.best_estimator_

    def model_evaluate(self, model, x_test: pd.DataFrame, y_test: pd.DataFrame):
        y_pred = model.predict(x_test)
        y_prob = model.predict_proba(x_test)[:, 1]

        print("混淆矩陣:")
        print(confusion_matrix(y_test, y_pred))

        print("\n分類報告:")
        print(classification_report(y_test, y_pred))

        print("logloss:", log_loss(y_test, y_prob))
        print("AUC:", roc_auc_score(y_test, y_prob))

        xgb.plot_importance(model, max_num_features=10)
        plt.title("Feature Importance")
        plt.show()

        importance = model.get_booster().get_score(importance_type='gain')
        sorted_features = sorted(importance.items(), key=lambda x: x[1], reverse=True)
        print("\n📊 特徵重要性前 10 名:")
        for f, s in sorted_features[:10]:
            print(f"{f}: {s:.4f}")

    def output_model(self, X_res: pd.DataFrame, y_res: pd.DataFrame, best_model):
        print("✅ 使用最佳參數重新訓練最終模型:")
        print(best_model.get_params())
        best_model.fit(X_res, y_res, eval_metric='auc', verbose=True)
        self.upload_model(best_model, self.MODEL_NAME)

    @staticmethod
    def create_label(df: pd.DataFrame) -> pd.DataFrame:
        df = df.sort_values("data_date")
        labels_list = []
        for index, row in df.iterrows():
            today = row["data_date"]
            last_day = today - timedelta(days=29)
            label = df.loc[df["data_date"].between(last_day, today), "vip_class"].sum()
            labels_list.append(int(label > 0))
        df["label"] = labels_list
        return df

    @staticmethod
    def get_model():
        return xgb.XGBClassifier(
            booster='gbtree',
            objective='binary:logistic',
            enable_categorical=True,
            nthread=4,
            seed=901,
            n_jobs=-1
        )
