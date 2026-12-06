import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.preprocessing import LabelEncoder


df = pd.read_csv('raw_hand_data.csv') # Load the CSV file into a DataFrame
feature_columns = [col for col in df.columns if col not in ['label', 'filename']] # Exclude the label column

print(df.head())
print("DataFrame shape:", df.shape)



#cleaning data
#length of dataframe before cleaning
before_cleaning_length = len(df)
print(f"Length of DataFrame before cleaning: {before_cleaning_length}")

#remove no_hand_data rows
no_hand_data = (df[feature_columns] == 0).all(axis=1)
df_cleaned = df[~no_hand_data]
print(f"Number of rows removed with no hand data: {no_hand_data.sum()}")

#removing duplicates
before_duplicates = len(df_cleaned)
df_cleaned = df_cleaned.drop_duplicates(subset=feature_columns, keep='first').copy()
print(f"Number of duplicate rows removed: {before_duplicates - len(df_cleaned)}")

#length of dataframe after cleaning
after_cleaning_length = len(df_cleaned)
data_removed = before_cleaning_length - after_cleaning_length
print(f"Number of rows removed during cleaning: {data_removed}")
print(f"Length of DataFrame after cleaning: {after_cleaning_length}")



#describe the range of values

print(df_cleaned[feature_columns].describe())

#plotting distribution in bar chart
hand_data_values = df_cleaned['label'].value_counts().sort_index()
print(hand_data_values) # Count the occurrences of each label and sort by index

hand_data_values.plot(kind='bar', rot =0, color='skyblue', edgecolor='black')
plt.xlabel('Letter')
plt.ylabel('Number of Photos')
plt.title('Distribution of Hand Data')
plt.savefig('hand_data_distribution.png')
plt.show()

#hand postition

# 0 = wrist
# [1,2,3,4] = thumb
# [5,6,7,8] = index finger
# [9,10,11,12] = middle finger
# [13,14,15,16] = ring finger
# [17,18,19,20] = pinky finger


#wrist postion x y z
wrist_x = df_cleaned['x0'].copy()
wrist_y = df_cleaned['y0'].copy()
wrist_z = df_cleaned['z0'].copy()

for wristpos in range(21):
    df_cleaned[f'x{wristpos}'] = df_cleaned[f'x{wristpos}'] - wrist_x
    df_cleaned[f'y{wristpos}'] = df_cleaned[f'y{wristpos}'] - wrist_y
    df_cleaned[f'z{wristpos}'] = df_cleaned[f'z{wristpos}'] - wrist_z

## palm size = distance from wrist (0) to middle-finger knuckle (9)
# Pythagoras
palm_size = np.sqrt(df_cleaned['x9']**2 + df_cleaned['y9']**2 + df_cleaned['z9']**2)

for palmpos in range(21):
    #print("a")
    df_cleaned[f'x{palmpos}'] = df_cleaned[f'x{palmpos}'] / palm_size
    df_cleaned[f'y{palmpos}'] = df_cleaned[f'y{palmpos}'] / palm_size
    df_cleaned[f'z{palmpos}'] = df_cleaned[f'z{palmpos}'] / palm_size




check = np.sqrt(df_cleaned['x9']**2 + df_cleaned['y9']**2 + df_cleaned['z9']**2)
print(check.head())
    

#find distance from wrist to fingertips using Pythagoras theorem

fingertips = [4, 8, 12, 16, 20]

for tip in fingertips:
    df_cleaned[f'tip_dist_{tip}'] = np.sqrt(df_cleaned[f'x{tip}']**2 + df_cleaned[f'y{tip}']**2 + df_cleaned[f'z{tip}']**2)

print(df_cleaned[['label', 'tip_dist_8']].head(15))



#IQR rule for outlier detection
#find 1st and 3rd quartile for each fingertip distance
#divide the interquartile range by 1.5 and find the lower and upper bounds for each fingertip distance

tip_columns = [f'tip_dist_{tip}' for tip in fingertips]
df_cleaned[tip_columns].boxplot() #IQR rule

#before outliers
print("3 x IQR")
before_outliers = len(df_cleaned)
print(f"Before removing outliers: {before_outliers}")

#checking which images were removed during cleaning and outlier removal
before_df = df_cleaned.copy()

for col in tip_columns:
    q1 = df_cleaned[col].quantile(0.25)
    q3 = df_cleaned[col].quantile(0.75)
    iqr = q3 - q1
    # lower_bound = q1 - 1.5 * iqr
    # upper_bound = q3 + 1.5 * iqr

    lower_bound = q1 - 3 * iqr
    upper_bound = q3 + 3 * iqr

    inside = (df_cleaned[col] >= lower_bound) & (df_cleaned[col] <= upper_bound)
    df_cleaned = df_cleaned[inside]

#afteroutliers
after_outliers = len(df_cleaned)
print(f"After removing outliers: {after_outliers}")

removed = before_df[~before_df.index.isin(df_cleaned.index)]    
print(removed['label'].value_counts())
print(removed[tip_columns].max(axis=1).round(2).values)


#encoding labels and saving to clean csv file

encoder = LabelEncoder() #this will convert the labels to numbers for machine learning models
df_cleaned['label_num'] = encoder.fit_transform(df_cleaned['label']) #add new column with encoded labels

df_cleaned.to_csv('cleaned_hand_data.csv', index=False)

