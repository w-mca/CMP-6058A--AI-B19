import math
from collections import Counter

class KNN:
    '''
    k nearest neighbour from scratch
    '''
    def __init__(self, k=3, metric="euclidean"):
        self.k = k
        self.metric = metric

    def fit(self, X, y):
        #stores the data
        self.X_train = [list(row) for row in X]
        self.y_train = y

        return self

    def predict(self, X):
        predictions = []
        for x in X:
            prediction = predict_one(self.X_train, self.y_train, x, self.k, self.metric)
            predictions.append(prediction)

        return predictions


def euclidean_distance(point1, point2):
    #straight line distance between two hands
    total = 0

    for a, b in zip(point1, point2): #[0, 0] , [3, 4] zip runs the loop twice, 1st: a = 0, b = 3  2nd: a = 0, b = 4 
        total = total + (a - b) ** 2
    return math.sqrt(total)


#print(euclidean_distance([0, 0], [3, 4])) #should return 5.0

##Manhattan distance 

def manhattan_distance(point1, point2):
    #distance between two hands using manhattan distance
    total = 0
    for a, b in zip(point1, point2):
        total = total + abs(a - b)

    return float(total)

#print(manhattan_distance([0, 0], [3, 4])) #should return 7.0


def predict_one(train_x, train_y, new_hand, k, metric):
    #distance from the new hand to EVERY trained hand
    distances = []
    for train_hand, label in zip(train_x, train_y):
        if metric == "euclidean":
            d = euclidean_distance(train_hand, new_hand)
        else:
            d = manhattan_distance(train_hand, new_hand)

        distances.append((d, label))

    #sort the distances from smallest to largest
    distances.sort()

    #keep only the k closest hands

    nearest_neighbours = distances[:k] #first k elements of the sorted list
    nearest_labels = []

    for d, label in nearest_neighbours:
        nearest_labels.append(label)

    #count the most common label in the nearest labels

    return Counter(nearest_labels).most_common(1)[0][0]



if __name__ == "__main__":

    train_x = [[0, 0], [1, 1], [2, 2], [3, 3], [4, 4]]
    train_y = ["A", "A", "B", "B", "B"]

    print(predict_one(train_x, train_y, [0.5, 0.5], 3, "euclidean")) #should return A
    print(predict_one(train_x, train_y, [0.5, 0.5], 3, "manhattan")) #should return A
    print(predict_one(train_x, train_y, [3.5, 3.5], 3, "euclidean")) #should return B
    print(predict_one(train_x, train_y, [3.5, 3.5], 3, "manhattan")) #should return B

    model = KNN(k=3, metric="manhattan")

    model.fit(train_x, train_y)

    print(model.predict([[0.5, 0.5], [3.5, 3.5]]))