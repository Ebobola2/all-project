import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    classification_report,
    confusion_matrix
)
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline



df = pd.read_excel("fake_accounts_dataset.csv.xlsx")

print("Первые строки таблицы:")
print(df.head())

print("\nИнформация о данных:")
print(df.info())

print("\nРазмер таблицы:")
print(df.shape)


# ==========================================
# 2. Очистка данных
# ==========================================

# Удаление дубликатов
df = df.drop_duplicates()

# Замена пропущенных значений
df = df.fillna(df.median(numeric_only=True))

print("\nПосле очистки:")
print(df.info())


# ==========================================
# 3. Поиск подозрительных аккаунтов
# ==========================================

# Очень высокая активность
high_posts = df[
    df["posts_count"] > df["posts_count"].quantile(0.95)
]

# Очень низкая активность
low_posts = df[
    df["posts_count"] < df["posts_count"].quantile(0.05)
]

# Новые аккаунты с большим числом друзей
new_many_friends = df[
    (df["account_age_days"] < 100) &
    (df["friends_count"] > 300)
]

print("\nАккаунты с высокой активностью:")
print(len(high_posts))

print("\nАккаунты с низкой активностью:")
print(len(low_posts))

print("\nНовые аккаунты с большим количеством друзей:")
print(len(new_many_friends))


# ==========================================
# 4. Визуализация данных
# ==========================================

# График 1
plt.figure(figsize=(8, 5))

plt.scatter(
    df["friends_count"],
    df["posts_count"]
)

plt.xlabel("Количество друзей")
plt.ylabel("Количество постов")
plt.title("Друзья и посты")

plt.show()


# График 2
plt.figure(figsize=(8, 5))

plt.hist(
    df["account_age_days"],
    bins=20
)

plt.xlabel("Возраст аккаунта")
plt.ylabel("Количество аккаунтов")
plt.title("Возраст аккаунтов")

plt.show()


# ==========================================
# 5. Корреляционная матрица
# ==========================================

corr = df.corr(numeric_only=True)

plt.figure(figsize=(10, 7))

sns.heatmap(
    corr,
    annot=True,
    cmap="coolwarm"
)

plt.title("Корреляционная матрица")

plt.show()



# ==========================================
# 6. Подготовка данных для модели
# ==========================================

# Если в данных только 1 класс — создаем подозрительность вручную
if df["suspicious"].nunique() < 2:

    df["suspicious"] = (
        (
            (df["posts_count"] > df["posts_count"].quantile(0.90)) &
            (df["friends_count"] < df["friends_count"].quantile(0.25))
        )
        |
        (
            (df["account_age_days"] < 120) &
            (df["friends_count"] > df["friends_count"].quantile(0.90))
        )
        |
        (
            df["suspicious_tags_count"] >
            df["suspicious_tags_count"].quantile(0.90)
        )
    ).astype(int)


# Признаки
X = df.drop(columns=["user_id", "suspicious"])

# Целевая переменная
y = df["suspicious"]


# ==========================================
# 7. Разделение train/test
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
    stratify=y
)


# ==========================================
# 8. Обучение модели
# ==========================================

model = make_pipeline(
    StandardScaler(),
    LogisticRegression()
)

model.fit(X_train, y_train)


# ==========================================
# 9. Предсказания
# ==========================================

pred = model.predict(X_test)


# ==========================================
# 10. Метрики качества
# ==========================================

accuracy = accuracy_score(y_test, pred)
precision = precision_score(y_test, pred)
recall = recall_score(y_test, pred)

print("\nРезультаты модели:")
print("Accuracy:", round(accuracy, 2))
print("Precision:", round(precision, 2))
print("Recall:", round(recall, 2))

print("\nClassification Report:")
print(classification_report(y_test, pred))


# ==========================================
# 11. Матрица ошибок
# ==========================================

cm = confusion_matrix(y_test, pred)

plt.figure(figsize=(6, 5))

sns.heatmap(
    cm,
    annot=True,
    fmt="d"
)

plt.xlabel("Предсказано")
plt.ylabel("Реально")
plt.title("Матрица ошибок")

plt.show()
