# GM Music — Mood-Based Music Recommendation System

GM Music is a web application that recommends songs based on the user's mood. The main idea of this project is to take text input from the user, understand how they are feeling, and suggest songs that match that mood.

This project combines basic machine learning concepts with web development to build a simple and useful recommendation system.

---

## Project Structure

```
gm_music_app/
├── app.py               ← Backend (Flask + ML model)
├── music.csv            ← Song dataset
├── requirements.txt     ← Required libraries
├── templates/
│   └── index.html       ← Frontend UI
├── static/
│   └── style.css        ← Styling
└── README.md
```

---

## How to Run the Project

### Step 1: Install required libraries

```bash
pip install flask pandas scikit-learn
```

or

```bash
pip install -r requirements.txt
```

---

### Step 2: Run the application

```bash
python app.py
```

---

### Step 3: Open in browser

Open the following URL in your browser:

http://127.0.0.1:5000

---

## How the System Works

1. The user enters a sentence describing their mood (for example: "I feel very sad today")
2. The input is sent to the Flask backend
3. The text is converted into numerical form using TF-IDF
4. A Naive Bayes model predicts the mood
5. Songs with the same mood are selected from the dataset
6. The recommended songs are displayed on the webpage

---

## Machine Learning Used

* TF-IDF Vectorization for text processing
* Naive Bayes (MultinomialNB) for classification

Library used:

* scikit-learn

---

## Supported Moods

* Happy
* Sad
* Angry
* Calm
* Energetic
* Devotional
* Patriotic

---

## Dataset Format

The dataset is stored in a CSV file with the following format:

```
song,artist,mood
```

Example:

```
Happy,Pharrell Williams,happy
Hanuman Chalisa,Hariharan,devotional
Vande Mataram,A R Rahman,patriotic
```

---

## Adding New Songs

To add more songs:

1. Open the `music.csv` file
2. Add a new row in the format:

```
Song Name,Artist Name,mood
```

3. Save the file
4. Restart the application

---

## Technologies Used

* Python
* Flask
* Pandas
* scikit-learn
* HTML, CSS, JavaScript

---

## What I Learned

* How to combine machine learning with web development
* How text data can be converted into numerical features using TF-IDF
* How Naive Bayes works for classification problems
* Basics of building web applications using Flask

---

## Future Improvements

* Integration with Spotify API
* User login system
* Better model accuracy with a larger dataset
* Option to play songs directly

---

## Conclusion

This project demonstrates how machine learning and web development can be combined to build a simple recommendation system. It shows a practical use of text classification in a real-world scenario.

---


