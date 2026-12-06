import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import pickle
from sklearn.model_selection import train_test_split
from sklearn.model_selection import KFold
from sklearn.metrics import accuracy_score, balanced_accuracy_score, ConfusionMatrixDisplay
from sklearn.tree import DecisionTreeClassifier
from sklearn.neural_network import MLPClassifier

from knn import KNN

SEED = 2026 # randomness so results can be repeated
TEST_SIZE = 0.30 #70% train + tune, 30% locked for final test
N_FOLDS = 5 #5-fold cross validation

df = pd.read_csv('cleaned_hand_data.csv')

X = df.drop(columns=['label', 'label_num']).to_numpy() # 
y = df['label_num'].to_numpy()

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size = TEST_SIZE, stratify = y , random_state = SEED)

len_x = len(X_train)
len_x_test = len(X_test)

print(X.shape) #709 68: 63 coordinates + 5 fingertip distances
print(f"Length of x train: {len_x}")  #70 percent
print(f"Length of x test: {len_x_test}") #30 percent


#cross validation function
#kfold, accuracy score

cv = KFold(n_splits=N_FOLDS, shuffle=False)

def cross_validation(model, X_train, y_train):
    scores = []

    #val_idx - list of row numbers
    

    for train_idx, val_idx in cv.split(X_train): #.split hands row numbers
        #train on 4 parts
        model.fit(X_train[train_idx], y_train[train_idx]) #train_idx - hands rows of numbers

        #predict the part that was left out
        predictions = model.predict(X_train[val_idx])

        #score of prediction against real awnswers
        scores.append(accuracy_score(y_train[val_idx] ,predictions))

    return np.mean(scores)

print("kNN default CV accuracy:", cross_validation(KNN(), X_train, y_train))


print(" ")
print("KNN 5-FOLD CROSS-VALIDATION")

k_values = [1,3,5,7,9]
metrics_to_try = ["euclidean", "manhattan"]
knn_results = []
best_score = 0
best_settings = None

for k in k_values:
    for metric in metrics_to_try:
        score = cross_validation(KNN(k = k, metric= metric), X_train, y_train)
        knn_results.append((k, metric, score))

        print(f'k={k}, metric= {metric}, score= {score}')

        if score > best_score:
            best_score = score
            best_settings = (k, metric)

print("Best kNN", best_score, best_settings)    


print(" ")
print("DECISION TREE: 5-FOLD CROSS-VALIDATION")
#decision tree classifier

#baseline

#cross_validation(DecisionTreeClassifier(random_state=SEED, X_train, y_train))

dt_results = []
dt_best_score = 0
dt_best_settings = None
depth_values = [5, 10, 15, 20, None]
criterion_values = ["gini", "entropy"]

for depth in depth_values:
    for criterion in criterion_values:
        score = cross_validation(DecisionTreeClassifier(max_depth = depth, criterion = criterion, random_state= SEED), X_train, y_train)
        dt_results.append((depth, criterion, score))

        print(f'depth = {depth}, criterion = {criterion}, score = {score}')

        if score > dt_best_score:
            dt_best_score = score
            dt_best_settings = (depth, criterion)

print('Best decision tree classifier', dt_best_score, dt_best_settings)




print(" ")
print("MLP NEURAL NETWORK: 5-FOLD CROSS-VALIDATION")

mlp_results = []
mlp_best_score = 0
mlp_best_settings = None
layer_values = [(50), (100), (100, 50)]
lr_values = [0.001, 0.01]

for layer in layer_values:
    for lr in lr_values:
        score = cross_validation(MLPClassifier(hidden_layer_sizes = layer, learning_rate_init = lr, max_iter = 1000,  random_state = SEED, ), X_train, y_train)
        mlp_results.append((layer, lr, score))

        print(f'hidden layer = {layer}, lr values = {lr}, score = {score}')

        if score > mlp_best_score:
            mlp_best_score = score
            mlp_best_settings = (layer, lr)

print("best mlp classifer",  mlp_best_score, mlp_best_settings)



#best models:

print(" ")
print("BEST MODLES ON TRAINING")
print(" ")
print("KNN")

best_knn = KNN(k=best_settings[0], metric=best_settings[1])

best_knn.fit(X_train, y_train)

knn_train_predict = best_knn.predict(X_train)
knn_test_predict = best_knn.predict(X_test)

print("kNN train accuracy:", accuracy_score(y_train, knn_train_predict))
print("kNN test accuracy:", accuracy_score(y_test, knn_test_predict))
print("kNN test balanced accuracy:", balanced_accuracy_score(y_test, knn_test_predict))

print(" ")
print("Decision tree")

best_dt = DecisionTreeClassifier(max_depth = dt_best_settings[0], criterion = dt_best_settings[1], random_state=SEED)

best_dt.fit(X_train, y_train)

dt_train_predict = best_dt.predict(X_train)
dt_test_predict = best_dt.predict(X_test)

print("dt train accuracy:", accuracy_score(y_train, dt_train_predict))
print("dt test accuracy:", accuracy_score(y_test, dt_test_predict))
print("dt test balanced accuracy:", balanced_accuracy_score(y_test, dt_test_predict))

print(" ")
print("MLP")

best_mlp = MLPClassifier(hidden_layer_sizes= mlp_best_settings[0], learning_rate_init= mlp_best_settings[1], max_iter = 1000, random_state=SEED)

best_mlp.fit(X_train, y_train)

mlp_train_predict = best_mlp.predict(X_train)
mlp_test_predict = best_mlp.predict(X_test)

print("dt train accuracy:", accuracy_score(y_train, mlp_train_predict))
print("dt test accuracy:", accuracy_score(y_test, mlp_test_predict))
print("dt test balanced accuracy:", balanced_accuracy_score(y_test, mlp_test_predict))


#saving classifiers

# with open("best_mlp.pkl", "wb") as f:
#     pickle.dump(best_mlp, f)

# with open("best_knn.pkl", "wb") as f:
#     pickle.dump(best_knn, f)

# with open("best_dt.pkl", "wb") as f:
#     pickle.dump(best_dt, f)

#charts and plotting
#confusion matrix of best classifer

# letters = sorted(df['label'].unique())

# ConfusionMatrixDisplay.from_predictions(y_test, mlp_test_predict, display_labels=letters)

# plt.xlabel('letters')
# plt.ylabel('letters')
# plt.title('confusion matrix of mlp classifer')
# plt.savefig('Confusion_matrix.png')
# plt.show()


#plotting KNN

knn_table = pd.DataFrame(knn_results, columns=["k", "metric", "score"])

for metric in ['euclidean', 'manhattan']:
    knn_rows = knn_table[knn_table['metric'] == metric]
    plt.plot(knn_rows['k'], knn_rows['score'], marker = "o", label= metric )

plt.xlabel('k - number of neighbours')
plt.ylabel('5-fold cross- validation accuracy')
plt.title('KNN')
plt.legend()
plt.savefig('knn_visuals.png')
plt.show()

#plotting decision tree
dt_table = pd.DataFrame(dt_results, columns=["depth", "criterion", "score"])

#catching None
dt_table["depth"] =  dt_table["depth"].astype(str)

for criterion in ['gini', 'entropy']:
    dt_rows = dt_table[dt_table['criterion'] == criterion]
    plt.plot(dt_rows['depth'], dt_rows['score'], marker = "o", label = criterion)

plt.xlabel('max depth')
plt.ylabel('5-fold cross- validation accuracy')
plt.title('Decision  tree')
plt.legend()
plt.savefig('dt_visuals.png')
plt.show()

#plotting mlp
mlp_table = pd.DataFrame(mlp_results, columns=['layer', 'lr', 'score'] )

#converting tuple to str
mlp_table["layer"] = mlp_table["layer"].astype(str)

for layer in mlp_table["layer"].unique():
    mlp_rows = mlp_table[mlp_table['layer'] == layer]
    plt.plot(mlp_rows['lr'], mlp_rows['score'], marker = "o", label = layer)

plt.xlabel('learning rate')
plt.ylabel('5-fold cross- validation accuracy')
plt.title('MLP')
plt.legend()
plt.savefig('mlp_visuals.png')
plt.show()


#classiferies comparison
#creating default scores
print(" ")
print("Classifiers comparison")
knn_default = cross_validation(KNN(), X_train, y_train)
dt_default = cross_validation(DecisionTreeClassifier(random_state= SEED), X_train, y_train)
mlp_default = cross_validation(MLPClassifier(random_state= SEED, max_iter = 1000), X_train, y_train)

classifier_comparison = pd.DataFrame({
    "Default CV": [knn_default, dt_default, mlp_default],
    "Best CV": [best_score, dt_best_score, mlp_best_score],
    "Test": [accuracy_score(y_test, knn_test_predict), accuracy_score(y_test, dt_test_predict), accuracy_score(y_test, mlp_test_predict)],
}, index = ['kNN', 'Decision Tree', 'MLP'])

#printing table
print(classifier_comparison.round(3))
classifier_comparison.plot(kind = 'bar', rot = 0)


plt.title('Classifier comparison')
plt.ylim(0.7, 1.0)
plt.savefig("classifier comparison.png")
plt.show()

#save letter list for game
with open('letters.pkl', "wb") as f:
    pickle.dump(sorted(df['label'].unique()), f)