from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
import pandas as pd

# Load dataset
DATA_DIR = Path(__file__).resolve().parent / "data"
df = pd.read_csv(DATA_DIR / "supervised_dataset.csv")

print("Original dataset shape:", df.shape)

# Remove unnecessary index column
df = df.drop(columns=["Unnamed: 0"])

# Check duplicate records
print("Duplicate rows:", df.duplicated().sum())
print("Duplicate IDs:", df["_id"].duplicated().sum())

# Remove exact duplicate records
df = df.drop_duplicates().reset_index(drop=True)

print("Dataset shape after duplicate removal:", df.shape)

# Check missing values
print("\nMissing values per column:")
print(df.isnull().sum())

# Examine records containing missing values
missing_rows = df[df.isnull().any(axis=1)]

print("\nRecords with missing values:")
print(missing_rows.to_string(index=False))

# Remove records with missing behavioral features
df = df.dropna(subset=[
    "inter_api_access_duration(sec)",
    "api_access_uniqueness"
]).reset_index(drop=True)

print("\nDataset shape after missing value removal:", df.shape)
print("Remaining missing values:", df.isnull().sum().sum())

print("\nClass distribution:")
print(df["classification"].value_counts())

# Time unit standardization
# Convert session duration from minutes to seconds
df["vsession_duration(sec)"] = df["vsession_duration(min)"] * 60

# Remove original minute-based column
df = df.drop(columns=["vsession_duration(min)"])

# Verify time features
print("\n--- Time Unit Standardization ---")
print(df[[
    "inter_api_access_duration(sec)",
    "vsession_duration(sec)"
]].head())

# Separate features and target variable
X = df.drop(columns=["_id", "classification"])
y = df["classification"]

single_session = df[df["num_sessions"] == 1].copy()

print("Single session records:", len(single_session))

print("\nClass distribution:")
print(single_session["classification"].value_counts())

print("\nNumber of users:")
print(single_session["num_users"].value_counts())

print("\nSequence length statistics:")
print(single_session["sequence_length(count)"].describe())

# Split dataset into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    shuffle=True,
    stratify=y
)

# Display dataset sizes
print("\nTraining set shape:", X_train.shape)
print("Testing set shape:", X_test.shape)

# Check class distribution
print("\nTraining class distribution:")
print(y_train.value_counts())

print("\nTesting class distribution:")
print(y_test.value_counts())

# Examine categorical features
print("\nIP Type Distribution:")
print(X_train["ip_type"].value_counts())

print("\nSource Distribution:")
print(X_train["source"].value_counts())

print("\nCategorical columns:")
print(X_train.select_dtypes(include=["object", "string"]).columns.tolist())

# Define categorical columns
categorical_cols = ["ip_type", "source"]

# Create preprocessor
preprocessor = ColumnTransformer(
    transformers=[
        ("cat", OneHotEncoder(
            handle_unknown="ignore",
            sparse_output=False
        ), categorical_cols)
    ],
    remainder="passthrough",
    verbose_feature_names_out=False
)

# Fit only on training data
X_train_processed = preprocessor.fit_transform(X_train)

# Transform test data
X_test_processed = preprocessor.transform(X_test)

# Convert results to DataFrames
feature_names = preprocessor.get_feature_names_out()

X_train_processed = pd.DataFrame(
    X_train_processed,
    columns=feature_names,
    index=X_train.index
)

X_test_processed = pd.DataFrame(
    X_test_processed,
    columns=feature_names,
    index=X_test.index
)

print("\nProcessed training shape:", X_train_processed.shape)
print("Processed testing shape:", X_test_processed.shape)

print("\nProcessed features:")
print(feature_names)