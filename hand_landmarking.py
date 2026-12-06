import os #list folders 
import csv #read and write CSV files
import cv2 #image processing
import mediapipe as mp #hand tracking


# Initialize MediaPipe Hands solution

mp_hands = mp.solutions.hands
hand = mp_hands.Hands(
    static_image_mode=True, 
    max_num_hands=1,
    min_detection_confidence=0.5 #needs to be 50 percent sure before registering hand
)


#Make sure images are in correct files

Data_path = "./Datasets" 
row = [] #stores hand images

#looping through the dataset folders
for folder in sorted(os.listdir(Data_path)): #loop through folders in the dataset
    folder_path = os.path.join(Data_path, folder) #lists every thing in folder
    if not os.path.isdir(folder_path): #if it is not a directory, skip it
        continue

    print(f"Processing folder: {folder}") 

    # loop through the images in the folder
    for img_name in sorted(os.listdir(folder_path)):
        img_path = os.path.join(folder_path, img_name)
        img = cv2.imread(img_path) #read the image
        if img is None:
            continue #skip if image is not read properly

        # Convert the BGR image to RGB
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        results = hand.process(img_rgb)

        if results.multi_hand_landmarks: #if hand is detected
            landmarks = results.multi_hand_landmarks[0] #first hand detected
            vector = []
            for point in landmarks.landmark: #loop through each landmark
                vector.append(point.x) #append x coordinate
                vector.append(point.y) #append y coordinate
                vector.append(point.z) #append z coordinate (wrist point)

        else:
            vector = [0] * 63 #if no hand detected, fill with zeros


        label = img_name.split('_')[1].upper() #extract label from image name
        row.append(vector + [label]) #append folder name and vector to row


#building the coloums and writing to file

Headers = []

for i in range(21): #21 landmarks
    Headers.append(f"x{i}") #x coordinates
    Headers.append(f"y{i}") #y coordinates
    Headers.append(f"z{i}") #z coordinates
Headers.append("label") #label for the folder


with open("raw_hand_data.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(Headers) #write headers
    writer.writerows(row) #write data rows

print("Data extraction complete. CSV file created: raw_hand_data.csv")