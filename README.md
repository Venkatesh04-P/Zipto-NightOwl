# Zipto NightOwl – Data Analysis Project

**India AI Open – Round 2 Data Analyst Challenge**


## Dataset Download

Download the original orders dataset here:

[Download orders.csv](https://drive.google.com/file/d/1Fh3ERyXX4IXI5-XT8Qx4qyo5lNaJOJ9b/view?usp=drive_link)

After downloading, upload the file in the live dashboard.

## Project Links

- **GitHub Repository:** https://github.com/Venkatesh04-P/Zipto-NightOwl
- **Live Dashboard:** https://zipto-nightowl-uun6hmb3v78frn573svnep.streamlit.app/
- **Project Report:** https://drive.google.com/file/d/1y-u3djEEMizjLHI_2SLHnJTu8iXWQhsE/view?usp=drive_link

## About the Project
Zipto NightOwl is a data analysis project based on a food delivery dataset.

The main aim is to understand how food delivery orders perform during day and night. I used Python to clean the data, analyse business questions, calculate important metrics and create charts. I also developed an interactive dashboard using Streamlit.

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
10. Created charts, a Jupyter Notebook and an interactive dashboard.

## Tools Used

- Python
- Pandas
- NumPy
- Matplotlib
- Jupyter Notebook
- Streamlit
- Plotly
- Git and GitHub

## Some Results

- Total cleaned orders: 335,647
- Delivered orders: 316,981
- Night order share (official Q3 analysis): 17.12%
- Day average order value: ₹575.11
- Night average order value: ₹475.10
- Day on-time delivery: 66.58%
- Night on-time delivery: 80.31%
- Night customer repeat rate: 86.92%
- Free-delivery experiment lift: 15.22%

## Live Dashboard

[Open Zipto NightOwl Interactive Dashboard](https://zipto-nightowl-uun6hmb3v78frn573svnep.streamlit.app/)

## Project Files

- `analysis.py` – Python code for data cleaning and analysis.
- `Zipto_NightOwl_Analysis.ipynb` – Jupyter Notebook containing the analysis workflow.
- `dashboard.py` – Streamlit dashboard application.
- `questions.md` – Business questions provided for the challenge.
- `charts/` – Charts created during the analysis.
- `requirements.txt` – Python package requirements.

## How to Run the Project

Install the required packages:

```bash
pip install -r requirements.txt
```

Make sure the original challenge dataset files are available in the expected project locations. They are not included in this repository.

Run the dashboard:

```bash
python -m streamlit run dashboard.py
```

Open the notebook using Jupyter Notebook or VS Code to explore the analysis. The original dataset files are also required to execute the notebook from beginning to end.

## What I Learned

While doing this project, I learned how to work with real-world datasets, clean data using Pandas, analyse business problems, calculate business metrics, create charts and build an interactive dashboard using Streamlit.

This project also helped me improve my Python, data analysis and problem-solving skills.

## Author

**PIRKOJI VENKATESH**

B.Tech - Electronics and Communication Engineering