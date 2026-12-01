# Data Centric Programming Assignment 2026


# Questions

The following questions will be investigated using the collected spending data:

1. Which spending category has the highest total expenditure?
    * Compare the total amount spent across categories such as Groceries, Transport, Takeaway and Petrol.
2. Which payment method is used most frequently?
    * Analyse the number of transactions made using AIB and Revolut to identify which account is used more often.
3. At what time of day do I spend the most money?
    * Analyse transaction times to identify whether most spending occurs in the morning, afternoon or evening.


# Data Dictionary

Each row represents one transaction.

| Column | Data type | Units or format | How it was recorded |
| --- | --- | --- | --- |
| `date` | Date | `DD/MM/YYYY` | I recorded the transaction date shown in my banking app. |
| `transaction_time` | Time | `HH:MM` (24-hour clock) | I recorded the transaction time shown in my banking app. |
| `shop_name` | Text | No unit | I copied the merchant name or transaction description shown in my banking app. |
| `category` | Categorical text | No unit | I assigned a spending category based on the purchase, such as Food, Transport or Groceries. |
| `amount` | Decimal number | Euro (€) | I recorded the amount shown in my banking app. |
| `payment_method` | Categorical text | No unit | I recorded which account was used, such as AIB or Revolut. |
| `transaction_type` | Categorical text | No unit | I recorded how the payment was made using labels such as Card, Apple Pay and Revolut. |


# Description of the project

Since I have gotten my Job i have been spending alot of money.  Ive been trying to start cutting down and saving. This project is about collecting and recording my personal spending data from AIB & Revolut and help me identify what im spending the most on and where i can save my money. The dataset is manually collected and stored in a CSV file called data.csv. Each row represents an individual transaction. My goal is to track daily transactions, identify spending habits, understand where my money is being spent and to start saving.

## Data Collection Method

Data is collected manually by reviewing my personal banking transactions and recording the relevant information in the CSV file.

To maintain consistency throughout the dataset, i used the following rules:

1. Dates are recorded in DD/MM/YYYY format.
2. Times are recorded using the 24-hour clock (HH:MM).
3. All transaction amounts are recorded in Euro 
4. Shop names are recorded using their transaction descriptions.
5. Categories are assigned based on the type of purchase.
6. Payment methods identify the bank or account used.
7. Transaction types identify how the payment was completed.
8. Each transaction is recorded as a separate row.

# Instructions for use

## Install the dependencies

Install Python 3 and open a terminal in the project folder containing `main.py` and `data.csv`. On macOS, create a virtual environment and install pandas and Matplotlib.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install pandas matplotlib
```


Python includes the `sqlite3` module, so it requires no separate installation.


## Run the tracker

On macOS, run `python main.py` from the project folder with the virtual environment active.

Choose option **1** to open the graph viewer. Use the tabs at the top to switch charts, including **Spending over time**. Close the graph window to return to the menu and choose **8** to exit.

![Terminal menu with the eight spending tracker options](screenshots/terminal-menu.png)

## Use your own spending data

- You can make a copy of `data.csv` if you want to keep my original data. Open `data.csv` and clear the transaction rows below the header. Keep the header and column order exactly as they are.
- Enter one transaction per row and fill in all seven columns using the data dictionary above. Use `DD/MM/YYYY` for dates, `HH:MM` in 24-hour time, and positive euro amounts with a decimal point. Use consistent labels for categories, accounts and transaction types.
- Save the file as `data.csv` in the project folder with at least one valid transaction, then run the program again. The tracker reloads the CSV and replaces the transactions in its SQLite database each time it starts.

# How it works:

1. **Load the CSV.** `load_data()` uses pandas to read `data.csv` into a DataFrame, which is a table the program can work with.
2. **Clean and validate the rows.** `clean_data()` trims extra spaces, removes the euro symbol so amounts can be treated as numbers, and converts the dates and times. It drops rows with missing or invalid values, amounts of zero or less, and duplicate transactions.
3. **Store and query the data.** The program writes the cleaned rows to the `transactions` table in SQLite. SQL queries calculate total and average spending by category, count transactions by account, and find purchases over €50.
4. **Analyse spending with pandas.** The program reads the SQLite table back into pandas. `calculate_spending_totals()` adds up spending by category or transaction type. The program also groups transactions by time of day and calculates daily totals in date order.
5. **Display the results.** The terminal menu opens the Matplotlib window. Each tab switches the chart in the same window. The daily totals appear as a line chart, and spending by transaction type appears as a pie chart.

# Findings

## Spending by category

Rental was my biggest expense at €580.00. Food came second at €197.90, making it the first category I would look at to see where I could cut back. This shows me i really need to start eating at home for financial and health reasons. im spending far too much money eating out.

![Bar chart showing total spending by category, with rental and food at the top](screenshots/spending-by-category.png)

## Which account I used and when I spent most

I used AIB for 26 transactions and Revolut for 9. I spent the most in the morning (€488.75) and the least at night (€13.92). This is not surprising as my default card in my apple wallet is my aib one and its teh one i most commonly use. 

![Terminal output showing transaction counts by account, spending by time of day, and the tracker menu](screenshots/terminal-results.png)

## Spending over time

Most days with recorded transactions were below €50. My highest daily total was about €440 in early November. This was when i was doing a music video and i needed to rent some lighting and camera gear. The thing ive noticed is that most days im always spending money.

![Line chart of daily spending with its highest point at about €440 in early November](screenshots/spending-over-time.png)

## Spending by transaction type

Transactions labelled Revolut made up 75.2% of the total amount spent, followed by Apple Pay at 14.4% and Card at 10.4%. Even though revolut had less transactions it makes the most amound by total spending as it has a large outlier because of my large spending on retal gear. 

![Pie chart showing the share of total spending for Revolut, Apple Pay and Card](screenshots/spending-by-transaction-type.png)

# List of files in the project

| **Files** | **Source** |
| --- | --- |
| `main.py` | Python code I developed for the spending tracker, with AI assistance. |
| `data.csv` | Spending records I entered manually from my AIB and Revolut transactions. |
| `spending.db` | SQLite database generated by the tracker from the cleaned spending records. |
| `README.md` | Based on the assignment template, with my project details and AI-assisted editing. |
| `.vscode/settings.json` | VS Code settings for this project. |
| `screenshots/` | Five screenshots I took of the tracker’s menu, terminal results, and charts. |


# References

  - I referred to my own Leaving Certificate Computer Science project, which involved a similar type of data  analysis. [Nvidia Stock Analysis](https://github.com/diyonshibu/Nvidia-Stock-Analysis)
- [W3Schools pandas tutorial](https://www.w3schools.com/python/pandas/)
- [W3Schools Matplotlib pie charts tutorial](https://www.w3schools.com/python/matplotlib_pie_charts.asp)
- [W3Schools Matplotlib line plots tutorial](https://www.w3schools.com/python/matplotlib_line.asp)
- [Matplotlib button widget example](https://matplotlib.org/stable/gallery/widgets/buttons.html)
- [GeeksforGeeks guide to connecting to SQLite in Python](https://www.geeksforgeeks.org/python/python-sqlite-connecting-to-database/)

# What I am most proud of in the assignment

The thing i am most proud of is that i was able to get valueble insights into my spending habbits which is activly helping me in my savings, i was able to identify that i spend the most amount of money on food, not considering the outlier of the rental gear which is not an active part of my spending habbit. Im also proud of the fact that i was able to brush up on my pandas and matplotlib skills and i was able to use my previous leaving cert project as a reference point, which im very happy about. 


# What I learned
Like I mentioned above, i was able to brush up on my pandas, and my matplotlib skills. I also learned how to implement sql databases and queries within python and how to use the sqlite3 module. 

I used `to_sql()` to save the cleaned data to SQLite and `read_sql()` to load it back into pandas for analysis.

One pandas feature I used was `errors="coerce"`. It turns invalid dates, times and amounts into missing values so I can remove those rows during cleaning.

I also learned how to connect Matplotlib buttons to functions so users can switch charts in the same window. When switching from a pie chart to a bar chart, I had to reset the plot’s aspect ratio so the bars and labels were readable again.
