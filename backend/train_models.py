import os
import requests
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout, BatchNormalization
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
from tensorflow.keras.regularizers import l2
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score, roc_auc_score, confusion_matrix, 
    classification_report, roc_curve
)
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier

# 10. Ensure reproducibility (set random seeds)
SEED = 42
np.random.seed(SEED)
tf.random.set_seed(SEED)

# Create necessary directories
os.makedirs("models", exist_ok=True)
os.makedirs("data", exist_ok=True)
os.makedirs("plots", exist_ok=True)

# ---------------------------------------------------------
# 1. Data Fetching
# ---------------------------------------------------------

def fetch_uci_heart_disease():
    print("Fetching UCI Heart Disease dataset...")
    url = "https://archive.ics.uci.edu/ml/machine-learning-databases/heart-disease/processed.cleveland.data"
    response = requests.get(url)
    with open("data/heart.csv", "w") as f:
        f.write(response.text)
    print("Dataset saved to data/heart.csv")

def fetch_pima_diabetes():
    print("Fetching Pima Indians Diabetes dataset...")
    url = "https://raw.githubusercontent.com/jbrownlee/Datasets/master/pima-indians-diabetes.data.csv"
    response = requests.get(url)
    with open("data/diabetes.csv", "w") as f:
        f.write(response.text)
    print("Dataset saved to data/diabetes.csv")

# ---------------------------------------------------------
# 2. Data Loading & Preprocessing
# ---------------------------------------------------------
# 6. Modularize code into reusable functions
def load_and_preprocess_heart():
    if not os.path.exists("data/heart.csv"):
        fetch_uci_heart_disease()

    columns = [
        "age", "sex", "cp", "trestbps", "chol", "fbs", "restecg", 
        "thalach", "exang", "oldpeak", "slope", "ca", "thal", "target"
    ]
    df = pd.read_csv("data/heart.csv", names=columns, na_values="?")
    df = df.dropna()

    X = df.drop("target", axis=1)
    y = (df["target"] > 0).astype(int)
    
    return train_test_split(X, y, test_size=0.2, random_state=SEED, stratify=y), X.columns

def load_and_preprocess_diabetes():
    if not os.path.exists("data/diabetes.csv"):
        fetch_pima_diabetes()

    columns = [
        "Pregnancies", "Glucose", "BloodPressure", "SkinThickness", 
        "Insulin", "BMI", "DiabetesPedigreeFunction", "Age", "Outcome"
    ]
    df = pd.read_csv("data/diabetes.csv", names=columns)

    cols_with_zero = ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]
    for col in cols_with_zero:
        df[col] = df[col].replace(0, df[df[col] > 0][col].median())

    X = df.drop("Outcome", axis=1)
    y = df["Outcome"]
    
    return train_test_split(X, y, test_size=0.2, random_state=SEED, stratify=y), X.columns

# ---------------------------------------------------------
# 3. Model Building (DNN)
# ---------------------------------------------------------

def build_dnn(input_dim):
    # 9. Avoid overfitting using dropout and L2 regularization
    model = Sequential([
        Dense(32, activation='relu', input_shape=(input_dim,), kernel_regularizer=l2(0.01)),
        BatchNormalization(),
        Dropout(0.4),
        Dense(16, activation='relu', kernel_regularizer=l2(0.01)),
        Dropout(0.3),
        Dense(1, activation='sigmoid')
    ])
    model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
    return model

# ---------------------------------------------------------
# 4. Visualization Utilities
# ---------------------------------------------------------

def plot_training_history(history, dataset_name):
    """8. Plot training history (for DNN)"""
    plt.figure(figsize=(12, 4))
    
    plt.subplot(1, 2, 1)
    plt.plot(history.history['accuracy'], label='Train Accuracy')
    plt.plot(history.history['val_accuracy'], label='Val Accuracy')
    plt.title(f'{dataset_name.capitalize()} - DNN Accuracy')
    plt.xlabel('Epoch')
    plt.ylabel('Accuracy')
    plt.legend()
    
    plt.subplot(1, 2, 2)
    plt.plot(history.history['loss'], label='Train Loss')
    plt.plot(history.history['val_loss'], label='Val Loss')
    plt.title(f'{dataset_name.capitalize()} - DNN Loss')
    plt.xlabel('Epoch')
    plt.ylabel('Loss')
    plt.legend()
    
    plt.tight_layout()
    plt.savefig(f"plots/{dataset_name}_dnn_history.png")
    plt.close()

def plot_roc_curves(results, dataset_name):
    """8. Plot ROC curves"""
    plt.figure(figsize=(10, 8))
    for name, data in results.items():
        if 'fpr' in data and 'tpr' in data:
            plt.plot(data['fpr'], data['tpr'], lw=2, label=f"{name} (AUC = {data['roc_auc']:.3f})")
            
    plt.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--', label='Random Classifier (AUC = 0.50)')
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.05])
    plt.xlabel('False Positive Rate')
    plt.ylabel('True Positive Rate')
    plt.title(f'ROC Curves Comparison - {dataset_name.capitalize()} Dataset')
    plt.legend(loc='lower right')
    plt.savefig(f"plots/{dataset_name}_roc_curves.png")
    plt.close()

def plot_feature_importance(model, feature_names, model_name, dataset_name):
    """5. Plot feature importance for XGBoost/LightGBM/RF"""
    if hasattr(model, 'feature_importances_'):
        importances = model.feature_importances_
        indices = np.argsort(importances)
        
        plt.figure(figsize=(10, 6))
        plt.title(f"Feature Importances - {model_name} ({dataset_name.capitalize()})")
        plt.barh(range(len(indices)), importances[indices], color='b', align='center')
        plt.yticks(range(len(indices)), [feature_names[i] for i in indices])
        plt.xlabel('Relative Importance')
        plt.tight_layout()
        plt.savefig(f"plots/{dataset_name}_{model_name.replace(' ', '_').lower()}_feature_importances.png")
        plt.close()

# ---------------------------------------------------------
# 5. Core Training and Evaluation Pipeline
# ---------------------------------------------------------

def train_and_evaluate(dataset_name, data_splits, feature_names):
    X_train, X_test, y_train, y_test = data_splits
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # 7. Save scaler and model properly
    joblib.dump(scaler, f"models/{dataset_name}_scaler.pkl")
    
    # 1. Add Gradient Boosting models (XGBoost, LightGBM, Random Forest)
    # 9. Use proper hyperparameters for XGBoost and LightGBM
    models = {
        'Logistic Regression': LogisticRegression(random_state=SEED, max_iter=1000),
        'Random Forest': RandomForestClassifier(n_estimators=100, max_depth=5, min_samples_split=5, random_state=SEED),
        'XGBoost': XGBClassifier(use_label_encoder=False, eval_metric='logloss', random_state=SEED, max_depth=4, learning_rate=0.05, n_estimators=100, subsample=0.8),
        'LightGBM': LGBMClassifier(random_state=SEED, max_depth=4, learning_rate=0.05, n_estimators=100, subsample=0.8, verbose=-1)
    }

    results = {}
    
    print(f"\n{'='*80}")
    print(f" TRAINING MODELS FOR {dataset_name.upper()} DATASET ")
    print(f"{'='*80}\n")

    # 4. Use k-fold cross-validation (k=5) for traditional ML models
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    
    for name, model in models.items():
        print(f"Training {name}...")
        
        # Cross-validation
        cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=skf, scoring='accuracy')
        
        # Train on full training set
        model.fit(X_train_scaled, y_train)
        
        # Predictions
        y_pred = model.predict(X_test_scaled)
        y_pred_prob = model.predict_proba(X_test_scaled)[:, 1]
        
        # 3. Add ROC-AUC score
        acc = accuracy_score(y_test, y_pred)
        roc = roc_auc_score(y_test, y_pred_prob)
        fpr, tpr, _ = roc_curve(y_test, y_pred_prob)
        
        results[name] = {
            'accuracy': acc,
            'roc_auc': roc,
            'cv_mean': cv_scores.mean(),
            'cv_std': cv_scores.std(),
            'fpr': fpr,
            'tpr': tpr,
            'model': model
        }
        
        print(f"  CV Accuracy (5-fold): {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")
        print(f"  Test Accuracy:        {acc:.4f}")
        print(f"  Test ROC-AUC:         {roc:.4f}")
        
        # 5. Plot feature importance for XGBoost/LightGBM/RF
        if name in ['XGBoost', 'LightGBM', 'Random Forest']:
            plot_feature_importance(model, feature_names.tolist(), name, dataset_name)
            
    # Train DNN
    print(f"Training Deep Neural Network ({dataset_name})...")
    dnn = build_dnn(X_train_scaled.shape[1])
    early_stop = EarlyStopping(monitor='val_loss', patience=15, restore_best_weights=True)
    reduce_lr = ReduceLROnPlateau(monitor='val_loss', patience=5, factor=0.5, min_lr=1e-5)
    
    history = dnn.fit(
        X_train_scaled, y_train, 
        epochs=150, batch_size=32, 
        validation_data=(X_test_scaled, y_test), 
        callbacks=[early_stop, reduce_lr], 
        verbose=0
    )
    
    # 8. Plot training history (for DNN)
    plot_training_history(history, dataset_name)
    
    # DNN Predictions
    y_pred_prob_dnn = dnn.predict(X_test_scaled, verbose=0).flatten()
    y_pred_dnn = (y_pred_prob_dnn > 0.5).astype(int)
    
    acc_dnn = accuracy_score(y_test, y_pred_dnn)
    roc_dnn = roc_auc_score(y_test, y_pred_prob_dnn)
    fpr_dnn, tpr_dnn, _ = roc_curve(y_test, y_pred_prob_dnn)
    
    results['DNN'] = {
        'accuracy': acc_dnn,
        'roc_auc': roc_dnn,
        'cv_mean': 0.0, # N/A for DNN in this setup
        'cv_std': 0.0,
        'fpr': fpr_dnn,
        'tpr': tpr_dnn,
        'model': dnn
    }
    
    print(f"  Test Accuracy:        {acc_dnn:.4f}")
    print(f"  Test ROC-AUC:         {roc_dnn:.4f}")

    # 8. Plot ROC curves
    plot_roc_curves(results, dataset_name)

    # 2. Compare all models and print a formatted comparison table
    print(f"\n{'-'*80}")
    print(f" MODEL COMPARISON ({dataset_name.upper()}) ")
    print(f"{'-'*80}")
    print(f"{'Model':<20} | {'Test Accuracy':<15} | {'ROC-AUC Score':<15} | {'CV Accuracy (5-fold)':<20}")
    print("-" * 80)
    
    best_model_name = None
    best_roc = 0.0
    
    for name, res in results.items():
        cv_str = f"{res['cv_mean']:.4f} +/- {res['cv_std']:.4f}" if res['cv_mean'] > 0 else "N/A"
        print(f"{name:<20} | {res['accuracy']:<15.4f} | {res['roc_auc']:<15.4f} | {cv_str}")
        
        # 7. Save best performing model automatically (Logic relies on ROC-AUC)
        if res['roc_auc'] > best_roc:
            best_roc = res['roc_auc']
            best_model_name = name

    print("-" * 80)
    print(f"[*] BEST PERFORMING MODEL: {best_model_name} (ROC-AUC: {best_roc:.4f})")
    
    # 3. Add classification report and confusion matrix for best model
    best_model = results[best_model_name]['model']
    
    if best_model_name == 'DNN':
        y_pred_best = (best_model.predict(X_test_scaled, verbose=0).flatten() > 0.5).astype(int)
    else:
        y_pred_best = best_model.predict(X_test_scaled)
        
    print(f"\nConfusion Matrix ({best_model_name}):")
    print(confusion_matrix(y_test, y_pred_best))
    print(f"\nClassification Report ({best_model_name}):")
    print(classification_report(y_test, y_pred_best))

    # Save models: 
    # 1. We keep saving the DNN to support main.py's `load_model("...keras")`
    dnn.save(f"models/{dataset_name}_dnn.keras")
    
    # 2. We also explicitly save the absolute best model
    if best_model_name != 'DNN':
        joblib.dump(best_model, f"models/{dataset_name}_best_ml_model.pkl")
    else:
        dnn.save(f"models/{dataset_name}_best_model.keras")

    print(f"\nModels and scaler for {dataset_name} saved successfully.")

if __name__ == "__main__":
    print("STARTING ML MODEL TRAINING PIPELINE...")
    
    # Train Heart Disease Models
    data_splits_heart, features_heart = load_and_preprocess_heart()
    train_and_evaluate("heart", data_splits_heart, features_heart)
    
    # Train Diabetes Models
    data_splits_diabetes, features_diabetes = load_and_preprocess_diabetes()
    train_and_evaluate("diabetes", data_splits_diabetes, features_diabetes)
    
    print("\n[SUCCESS] All models trained and saved to 'models/' directory.")
    print("[SUCCESS] All visualizations saved to 'plots/' directory.")
