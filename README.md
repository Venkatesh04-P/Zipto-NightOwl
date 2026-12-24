# Zipto NightOwl – Data Analysis Project

**India AI Open – Round 2 Data Analyst Challenge**

## About the Project

This is a data analysis project based on the Zipto NightOwl food delivery dataset.

The main aim is to understand how food delivery orders perform during day and night. I used Python to clean the data, analyse different business questions and create charts. I also developed an interactive dashboard using Streamlit.

## What I Did in This Project

1. Cleaned the raw order data and removed duplicate records.
2. Handled test orders and missing values.
3. Standardised city names.
4. Worked with different timestamp formats (UTC and IST).
5. Compared day and night orders.
6. Analysed delivery time and on-time delivery.
7. Checked customer repeat orders and refund rates.
8. Calculated contribution margin for day and night orders.
9. Analysed the free-delivery experiment.
10. Created charts and an interactive dashboard.

## Tools Used

- Python
- Pandas
- NumPy
- Matplotlib
- Streamlit
- Git and GitHub

## Some Results

- Total cleaned orders: 335,647
- Delivered orders: 316,981
- Night order share: 17.12%
- Day average order value: ₹575.11
- Night average order value: ₹475.10
- Day on-time delivery: 66.58%
- Night on-time delivery: 80.31%
- Night customer repeat rate: 86.92%
- Free-delivery experiment lift: 15.22%

## Project Files

- `analysis.py` – Python code for data cleaning and analysis.
- `dashboard.py` – Streamlit dashboard.
- `questions.md` – Business questions provided for the challenge.
- `charts/` – Charts created during the analysis.

## How to Run the Dashboard

Install the required packages:

```bash
pip install pandas numpy matplotlib streamlit
```

Run the dashboard:

```bash
python -m streamlit run dashboard.py
```

## What I Learned

While doing this project, I learned how to work with real-world datasets, clean data using Pandas, analyse business problems, create charts and build an interactive dashboard using Streamlit.

This project also helped me improve my Python and data analysis skills.

## Author

**PIRKOJI VENKATESH**

B.Tech – Electronics and Communication Engineering