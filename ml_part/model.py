import  pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error
from sklearn.metrics import mean_absolute_percentage_error as mape
import numpy as np


print('##########################################')
print('data log transformed:')
print('##########################################')

df = pd.read_csv("train_processed2.csv")

Q1 = df['price'].quantile(0.25)
Q3 = df['price'].quantile(0.75)
IQR = Q3 - Q1

lower_bound = Q1 - 1.5 * IQR
upper_bound = Q3 + 1.5 * IQR

df = df[(df['price'] >= lower_bound) & (df['price'] <= upper_bound)]

# ref_col_test = df["reference"]
# df = df.drop(columns=["reference"])


training_data = df.sample(frac=0.8, random_state=0)
test_data = df.drop(training_data.index)
ref_col_train = training_data['reference']
training_data = training_data.drop(columns=['reference'])
ref_col_test = test_data["reference"]
test_data = test_data.drop(columns=['reference'])

X_train = training_data.drop(columns=["price"])
y_train = training_data["price"]

X_test = test_data.drop(columns=["price"])
y_test = test_data["price"]

y_train_log = np.log1p(y_train)
y_test_log = np.log1p(y_test)
y_train_log = y_train_log.rename("log_price")
y_test_log = y_test_log.rename("log_price")
save_training = pd.concat([X_train, y_train_log, y_train, ref_col_train], axis=1)
save_testing = pd.concat([X_test, y_test_log, y_test, ref_col_test], axis=1)

save_training.to_csv("training_data.csv", index=False)
save_testing.to_csv("testing_data.csv", index=False)

# xx = pd.read_csv("testing_data.csv")
# print(test_data.head())
# print(xx.head())
# print(y_test_log.head())

model = HistGradientBoostingRegressor(
    learning_rate=0.05,
    max_depth=12,
    max_leaf_nodes=31,
    min_samples_leaf=20,
    l2_regularization=1.0,
    max_iter=800,
    early_stopping=True,
    )

# from sklearn import svm
# from sklearn import datasets
#
# iris = datasets.load_iris()
# X, y = iris.data, iris.target
#
# clf = svm.SVC()
# clf.fit(X, y)


model.fit(X_train, y_train_log)

train_pred = model.predict(X_train)
test_pred = model.predict(X_test)

print("test MAE:", mean_absolute_error(y_test_log, test_pred))
print("train MAE:", mean_absolute_error(y_train_log, train_pred))
print("test MAPE:", mape(y_test_log, test_pred))
print("train MAPE:", mape(y_train_log, train_pred))


#############################################
# print the true values and predictions
#############################################
# pred_te = np.expm1(test_pred)
# y_te = np.expm1(y_test_log)
# nn = 0
#
# print("")
# print("log shit:")
# print('')
# # print(y_test_log.head())
#
# test_pred_series_log = pd.Series(test_pred, index=y_test_log.index)
# for i in y_test_log.index:
#     print('predicted test:',test_pred_series_log.get(i), 'actual test:',y_test_log.get(i))
#     if(nn > 9):
#         break
#     nn+=1
# nn = 0
# print("")
# print("real shit:")
# print('')
# test_pred_series = pd.Series(pred_te, index=y_te.index)
# for i in y_te.index:
#     print('predicted test:',test_pred_series.get(i), 'actual test:',y_te.get(i))
#     if(nn > 9):
#         break
#     nn+=1
#############################################



##########################
# SAVE-LOAD using joblib #
##########################
import joblib

# save
joblib.dump(model, "model.pkl")

# load
clf2 = joblib.load("model.pkl")

dff = pd.read_csv("testing_data.csv")
dff = dff.drop(columns=['reference', 'price'])
test = dff['log_price']
testll = dff.drop(columns=['log_price'])
xx = clf2.predict(testll)
print("test MAE:", mean_absolute_error(test, xx))
#############################################
