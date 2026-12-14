"""
Validation script for expense training dataset.
"""
import pandas as pd

# Load dataset
df = pd.read_csv('ml/training_data/expense_training_data.csv')

print("=" * 60)
print("EXPENSE TRAINING DATASET VALIDATION REPORT")
print("=" * 60)

# Basic statistics
print(f"\n✅ TOTAL RECORDS: {len(df)}")
print(f"✅ EXPECTED: 200")
print(f"✅ MATCH: {'YES' if len(df) == 200 else 'NO'}")

# Category distribution
print("\n" + "=" * 60)
print("CATEGORY DISTRIBUTION")
print("=" * 60)
category_counts = df['category'].value_counts().sort_index()
print(category_counts)

# Check if all categories have exactly 20 records
all_20 = all(count == 20 for count in category_counts.values)
print(f"\n✅ All categories have 20 records: {'YES' if all_20 else 'NO'}")

# Unique categories
unique_cats = sorted(df['category'].unique())
print(f"\n✅ UNIQUE CATEGORIES: {len(unique_cats)}")
print(f"Categories: {', '.join(unique_cats)}")

# Data quality checks
print("\n" + "=" * 60)
print("DATA QUALITY CHECKS")
print("=" * 60)
print(f"✅ Null values in description: {df['description'].isnull().sum()}")
print(f"✅ Null values in category: {df['category'].isnull().sum()}")
print(f"✅ Duplicate descriptions: {df['description'].duplicated().sum()}")
print(f"✅ Empty descriptions: {(df['description'].str.strip() == '').sum()}")
print(f"✅ Empty categories: {(df['category'].str.strip() == '').sum()}")

# Description length statistics
print("\n" + "=" * 60)
print("DESCRIPTION LENGTH STATISTICS")
print("=" * 60)
desc_lengths = df['description'].str.len()
print(f"Minimum length: {desc_lengths.min()} characters")
print(f"Maximum length: {desc_lengths.max()} characters")
print(f"Average length: {desc_lengths.mean():.2f} characters")
print(f"Median length: {desc_lengths.median():.0f} characters")

# Sample records per category
print("\n" + "=" * 60)
print("SAMPLE RECORDS (3 per category)")
print("=" * 60)
for cat in unique_cats:
    print(f"\n{cat}:")
    samples = df[df['category'] == cat]['description'].head(3).tolist()
    for i, desc in enumerate(samples, 1):
        print(f"  {i}. {desc}")

# Final validation summary
print("\n" + "=" * 60)
print("VALIDATION SUMMARY")
print("=" * 60)

validation_checks = [
    (len(df) == 200, "Total records = 200"),
    (len(unique_cats) == 10, "Unique categories = 10"),
    (all_20, "All categories have 20 records"),
    (df['description'].isnull().sum() == 0, "No null descriptions"),
    (df['category'].isnull().sum() == 0, "No null categories"),
    (df['description'].duplicated().sum() == 0, "No duplicate descriptions"),
    ((df['description'].str.strip() == '').sum() == 0, "No empty descriptions"),
    ((df['category'].str.strip() == '').sum() == 0, "No empty categories"),
]

all_passed = all(check[0] for check in validation_checks)

for passed, description in validation_checks:
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status}: {description}")

print("\n" + "=" * 60)
if all_passed:
    print("🎉 ALL VALIDATION CHECKS PASSED!")
    print("Dataset is ready for ML model training.")
else:
    print("⚠️ SOME VALIDATION CHECKS FAILED!")
    print("Please review the dataset.")
print("=" * 60)
