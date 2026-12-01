try:
    import pandas as pd 
    import matplotlib.pyplot as plt
    from matplotlib.widgets import Button
    import sqlite3
except ImportError as error:
    print("error loading module.")
    print(error)
    raise SystemExit

file_path = 'data.csv'

#this is my function to load the csv, it also does some error handling.
def load_data(file_path):
    try:
        df = pd.read_csv(file_path)
        print("Data loaded successfully.")
        return df
    except FileNotFoundError:
        print("Error: The file was not found.")
        return None
    except pd.errors.EmptyDataError:
        print("Error: The file is empty.")
        return None
    except pd.errors.ParserError:
        print("Error: The file could not be parsed.")
        return None

#this is the cleaning function
def clean_data(df):

    if df is not None:

        #im going to start of by stripping any whitespace from the text columns in the dataframe, 
        text_columns = df.select_dtypes(include="object").columns
        for column in text_columns:
            #im using astype to change the column type to string so i can use the str.strip() to remove any whitespace from the text columns.
            df[column] = df[column].astype("string").str.strip()



        #here i am changing the amount column to a numeric type, and removing the euro sign from it.
        df["amount"] = pd.to_numeric(
            df["amount"].astype("string").str.replace("€", "", regex=False).str.strip(),
            errors="coerce"
        )


        #just checking if the amounts column is cleaned up
        print(df["amount"].head())


        #here im changing the date column to a pandas datetime.
        df["date"] = pd.to_datetime(
            df["date"],
            #this is the date format that i have set 
            format="%d/%m/%Y",
            #if there is any invalid dates it will be set to Nat instead if raising an error. 
            errors="coerce"
        )


        #im changing the transaction_time to a pandas datetime.
        df["transaction_time"] = pd.to_datetime(
            #again im temporarily changing the column to a string so i can strip any whitespace
            df["transaction_time"].astype("string").str.strip(),
            #this is the format of the time i have set. 
            format="%H:%M",
            #if there are any invalid times it will be set to NaT  instead of raising an error.
            errors="coerce"
        ).dt.time


        #here im checking if there are any invalid dates
        if df["date"].isna().any():
            print("Some dates are invalid.")


        #checking for any invalid transaction times. 
        if df["transaction_time"].isna().any():
            print("Some transaction times are invalid.")


        #here i am checking if there are any invalid amounts
        if df["amount"].isna().any():
            print("Some amounts are invalid.")


        #i made an array to hold all the required columns so that i can check if any are missing
        required_columns = [
            "date",
            "transaction_time",
            "shop_name",
            "category",
            "amount",
            "payment_method",
            "transaction_type"
        ]

        #here i am checking for any rows with missing or invalid values
        missing_rows = df[required_columns].isna().any(axis=1)
        if missing_rows.any():
            print(f"Removing {missing_rows.sum()} row(s) with missing or invalid values.")
            df = df.loc[~missing_rows].copy()


        #here i am checking for any rows with negative values in the amounts column
        non_positive_amounts = df["amount"] <= 0
        if non_positive_amounts.any():
            print(f"Removing {non_positive_amounts.sum()} row(s) with non-positive amounts.")
            df = df.loc[~non_positive_amounts].copy()


        #here i am checking for any duplicate rows in the dataframe
        duplicate_rows = df.duplicated()
        if duplicate_rows.any():
            print(f"Removing {duplicate_rows.sum()} duplicate row(s).")
            df = df.loc[~duplicate_rows].copy()


        #here im checking the first 5 rows of the cleaned dataframe and printing the info of the dataframe to see if there are any issues with the data types.
        #print(df.head())
        # here im printing the info of the dataframe to see if there are any issues with the data types.
        #print(df.info())

    return df


#here i am creating a function to calculate the total spending by a given column, this will be used to calculate the total spending by category and transaction type.
def calculate_spending_totals(dataframe, group_column):
    grouped_totals = (dataframe.groupby(group_column)["amount"].sum().sort_values(ascending=False))
    return grouped_totals


df = load_data(file_path)
df = clean_data(df)


#here im setting up the connection to the sql database
connection = sqlite3.connect("spending.db")


#just checking if the dataframe is empty or not before inputing the csv data into it.
if df is not None:
    df.to_sql(
        "transactions", #table name
        connection,#database connection
        if_exists="replace",#if data already exists in the table then it will be replaced with the updated csv data. (i had an issue where updating my csv file and the sql data was not being updated)
        index=False #im disabling the index column
    )


    #just to let me know that the cleaned csv data has been transferred to the sql database.
    print("CSV data transferred to spending.db.")

    results = connection.execute("SELECT * FROM transactions LIMIT 5").fetchall()

    for row in results:
        print(row)

    #this is my sql query to see which category has the highest spending 
    #im selecting the category and the sum amount and grouping it by the respective category and ordering it by high to low 
    category_query = """
        SELECT category, SUM(amount) AS total_spent 
        FROM transactions
        GROUP BY category
        ORDER BY total_spent DESC
    """

    #here im running the sql query and storing the results in cantegory_reults
    category_results = connection.execute(category_query).fetchall()

    #here im printing the results
    print("\nTotal spending by category:")
    #im using a for loop to iterate through each categorys results,
    for category, total_spent in category_results:
        print(f"{category}: €{total_spent:.2f}")


    #here i am checking which payment method i use most
    #im selecting the payment method and counting the number of transactions of each payment method and storing it in a new column and grouping it my payment bethod and ording it from high to low.
    payment_query = """
        SELECT payment_method, COUNT(*) AS number_of_transactions
        FROM transactions
        GROUP BY payment_method
        ORDER BY number_of_transactions DESC
    """

    #printing the results
    payment_results = connection.execute(payment_query).fetchall()

    #once again im using a for loop to iterate through the different payment methods 
    print("\nTransactions by payment method:")
    for payment_method, count in payment_results:
        print(f"{payment_method}: {count} transactions")


    #here im checking the average spending per category 
    #im using the avg funtion to get teh average per category and group it by category and once again ordering it from high to low.
    average_query = """
        SELECT category, AVG(amount) AS average_spending
        FROM transactions
        GROUP BY category
        ORDER BY average_spending DESC
    """

    #printing the results 
    average_results = connection.execute(average_query).fetchall()

    print("\nAverage spending by category:")
    for category, average_spending in average_results:
        print(f"{category}: €{average_spending:.2f}")


    #here i am checking for any purchases over €50, im returing the shop name and category and the amount and ordering it from high to low.
    large_purchase_query = """
        SELECT shop_name, category, amount
        FROM transactions
        WHERE amount > 50
        ORDER BY amount DESC
    """

    #printing the results of the larg purchases
    large_purchase_results = connection.execute(large_purchase_query).fetchall()

    print("\nPurchases over €50:")
    for shop_name, category, amount in large_purchase_results:
        print(f"{shop_name} - {category}: €{amount:.2f}")


    #ANALYSIS

    #analyse spending by time of day using the agreed time boundaries
    analysis_df = pd.read_sql("SELECT * FROM transactions", connection)

    #im changing the date and transaction_time columns to pandas datetime so that i can use them to analyse the data.
    analysis_df["date"] = pd.to_datetime(analysis_df["date"],errors="coerce")

    #im changing the transaction_time column to a pandas datetime so that i can use it to analyse the data.
    analysis_df["transaction_time"] = pd.to_datetime(analysis_df["transaction_time"].astype("string"),format="%H:%M:%S.%f",errors="coerce")



    #im using this func to assign a time period to each transaction based on the hour of the transaction time.
    def assign_time_period(transaction_time):
        #using hour to store the transaction time hour
        hour = transaction_time.hour

        if hour >= 6 and hour < 12:
            return "Morning"
        
        if hour >= 12 and hour < 17:
            return "Afternoon"
        
        if hour >= 17 and hour < 23:
            return "Evening"

        #if hour >= 23 or hour < 6:
        return "Night"


    #im creating a new column in the alalysis_df called time_period and applying the assign_time_period function to the transaction_time column.
    analysis_df["time_period"] = analysis_df["transaction_time"].apply(assign_time_period)


    #here im grouping the analysis_df by time_period and summing the amount column and sorting it from high to low.
    time_results = (analysis_df.groupby("time_period")["amount"].sum().sort_values(ascending=False))


    #here im printing the sum of the amount for each time period
    print("\nTotal spending by time of day:")


    #im using a for loop to iterate through all the time periods,
    for time_period, total_spent in time_results.items():
        print(str(time_period) + ": €" + format(total_spent, ".2f"))

    #because i already sorted the values in the results i can just get the first index and value to get the highest spending time period and the total spent in that time period.
    highest_time_period = time_results.index[0]
    #same goes for the value of the highest spending time period, i can just get the first index of the values to get the total spent in that time period.
    highest_time_total = time_results.iloc[0]
    print("Highest spending time period: "+ str(highest_time_period)+ " (€"+ format(highest_time_total, ".2f")+ ")")


    #now im checking which transaction type has the highest spending
    transaction_type_results = (
        #getting the sum of amount grouped by transaction type and sorted from high to low.
        calculate_spending_totals(analysis_df, "transaction_type"))

    print("\nTotal spending by transaction type:")
    for transaction_type, total_spent in transaction_type_results.items():
        print(str(transaction_type) + ": €" + format(total_spent, ".2f"))


    #create a bar chart showing total spending by category
    category_chart_data = (
        calculate_spending_totals(analysis_df, "category"))


    #here i am creating a new dataframe called date_results that groups the analysis_df by date and sums the amount column
    date_results = (analysis_df.groupby("date")["amount"].sum().sort_index())

    
    #here i am creating a function to print the results
    def print_menu_results(title, result_lines):
        print("\n" + title)
        for result_line in result_lines:
            print(result_line)


    #here i am creating a function to open a Matplotlib graph viewer with tabs for each graph
    def open_graph_viewer(starting_graph="By category"):
        graph_figure, graph_axis = plt.subplots(figsize=(12, 7))
        graph_figure.subplots_adjust(left=0.16, right=0.96, bottom=0.16, top=0.78)


        #this is where i am creating the data for the different graphs
        #im uing panda series to create a series of the payment results and sorting it from high to low.
        payment_chart_data = pd.Series(dict(payment_results)).sort_values(ascending=False)


        average_chart_data = pd.Series(dict(average_results)).sort_values(ascending=False)


        #here im creating 2 arrays to hold the labels and amounts of purchases over €50, so that i can create a bar chart of the purchases over €50.
        large_purchase_labels = []
        large_purchase_amounts = []

        #im using a foor loop to iterate through the large purchase results and append the shop name and category to the labels array and the amount to the amounts array.
        for shop_name, category, amount in large_purchase_results:
            large_purchase_labels.append(shop_name + " - " + category)
            large_purchase_amounts.append(amount)

        #this is to make a panda series of the large purchase amounts and labels and sorting it from high to low.
        large_purchase_chart_data = pd.Series(large_purchase_amounts,index=large_purchase_labels)


        #im creating a tuple of the graph names so that i can use it to create the tabs for the different graphs.
        graph_names = (
            "By category",
            "Payment methods",
            "Average spend",
            "Over €50",
            "Time of day",
            "Transaction type",
            "Spending over time"
        )

        #an array to store the graph buttons
        graph_buttons = []

        #this is the function that will be called when a graph button is clicked, it will clear the current graph and display the selected graph.
        def display_graph(graph_name):
            graph_axis.clear()

            #depending on what the graph name is, it will set the graph data, title, x label and y label accordingly.
            if graph_name == "By category":
                graph_data = category_chart_data
                graph_title = "Total Spending by Category"
                graph_x_label = "Category"
                graph_y_label = "Total Spending (€)"


            elif graph_name == "Average spend":
                graph_data = average_chart_data
                graph_title = "Average Spending by Category"
                graph_x_label = "Category"
                graph_y_label = "Average Spending (€)"


            elif graph_name == "Over €50":
                graph_data = large_purchase_chart_data
                graph_title = "Purchases Over €50"
                graph_x_label = "Purchase"
                graph_y_label = "Amount (€)"


            elif graph_name == "Time of day":
                graph_data = time_results
                graph_title = "Total Spending by Time of Day"
                graph_x_label = "Time of Day"
                graph_y_label = "Total Spending (€)"


            elif graph_name == "Spending over time":
                graph_data = date_results
                graph_title = "Total Spending Over Time"
                graph_x_label = "Date"
                graph_y_label = "Daily Spending (€)"



            else:
                graph_data = transaction_type_results
                graph_title = "Total Spending by Transaction Type"
                graph_x_label = "Transaction Type"
                graph_y_label = "Total Spending (€)"


            #display daily spending as a line chart
            if graph_name == "Spending over time":
                graph_axis.set_aspect("auto")
                graph_data.plot(kind="line",ax=graph_axis,marker="o",color="steelblue")
                graph_axis.set_title(graph_title)
                graph_axis.set_xlabel(graph_x_label)
                graph_axis.set_ylabel(graph_y_label)
                graph_axis.tick_params(axis="x", rotation=45)
                graph_axis.grid(axis="y", linestyle="--", alpha=0.4)
                graph_axis.set_axisbelow(True)
                graph_figure.autofmt_xdate(rotation=45)

            #im using a pie chart here for the transaction type just to switch things up.
            elif graph_name == "Transaction type":
                #here im sorting the graph data from high to low so that the pie chart is easier to read.
                pie_data = graph_data.sort_values(ascending=False)
                pie_data.plot(kind="pie",ax=graph_axis,autopct="%1.1f%%",startangle=90,counterclock=False,legend=False)
                graph_axis.set_title(graph_title)
                graph_axis.set_xlabel("")
                graph_axis.set_ylabel("")
                #im adding a legend to the pie chart so that the user can see what each slice represents, and setting the title of the legend to the x label of the graph.
                graph_axis.legend(pie_data.index,title=graph_x_label,loc="center left",bbox_to_anchor=(1.02, 0.5))
                graph_axis.set_aspect("equal")

            else:
                #here im using a horizontal bar chart for the other graphs, and setting the aspect ratio to auto so that the bars are not stretched.
                graph_axis.set_aspect("auto")
                sorted_graph_data = graph_data.sort_values(ascending=True)
                graph_bars = sorted_graph_data.plot(kind="barh",ax=graph_axis,color="steelblue")
                graph_axis.set_title(graph_title)
                graph_axis.set_xlabel(graph_y_label)
                graph_axis.set_ylabel(graph_x_label)
                graph_axis.grid(axis="x", linestyle="--", alpha=0.4)
                graph_axis.set_axisbelow(True)

                #im adding value labels to the bars, if the graph is showing number of transactions then it will show the value as an integer
                if graph_y_label == "Number of Transactions":
                    value_labels = [str(int(value)) for value in sorted_graph_data]
                else:
                    # if the graph is showing total spending or average spending then it will show the amount in euros.
                    value_labels = ["€" + format(value, ",.2f") for value in sorted_graph_data]


                #here i am adding the value labels to the bars, and setting the padding to 5 so that the labels are not too close to the bars.
                graph_axis.bar_label(graph_bars.containers[0],labels=value_labels,padding=5)


            #here im using a for loop to set all the graph buttons styling. 
            for button_name, graph_button in graph_buttons:
                if button_name == graph_name:
                    graph_button.ax.set_facecolor("lightsteelblue")
                else:
                    graph_button.ax.set_facecolor("whitesmoke")

            #here im redrawing the graph canvas to show the updated graph.
            graph_figure.canvas.draw_idle()


        #here im creating the graph buttons and setting their position and size, and adding them to the graph_buttons array.
        button_gap = 0.01
        button_width = (0.94 - button_gap * (len(graph_names) - 1)) / len(graph_names)
        for button_number, graph_name in enumerate(graph_names):
            button_left = 0.03 + button_number * (button_width + button_gap)
            button_axis = graph_figure.add_axes([button_left, 0.84, button_width, 0.07])
            graph_button = Button(button_axis, graph_name)
            graph_buttons.append((graph_name, graph_button))
            graph_button.on_clicked(lambda event, selected_graph=graph_name: display_graph(selected_graph))

        display_graph(starting_graph)
        plt.show()


    #here im using a while loop to create the menu 
    #while the user doesnt choose to exit the program, it will keep showing the menu and asking for input.
    while True:
        print("\nPersonal Spending Tracker Menu")
        print("1. Open graph viewer")
        print("2. Spending by category")
        print("3. Payment methods")
        print("4. Average spending by category")
        print("5. Purchases over €50")
        print("6. Spending by time of day")
        print("7. Spending by transaction type")
        print("8. Exit")

        #here im grabbing the users input 
        menu_choice = input("Choose an option: ")


        #here are my conditial statements for the user input
        if menu_choice == "1":
            open_graph_viewer()

        elif menu_choice == "2":
            open_graph_viewer("By category")

        elif menu_choice == "3":
            open_graph_viewer("Payment methods")

        elif menu_choice == "4":
            open_graph_viewer("Average spend")

        elif menu_choice == "5":
            open_graph_viewer("Over €50")

        elif menu_choice == "6":
            open_graph_viewer("Time of day")

        elif menu_choice == "7":
            open_graph_viewer("Transaction type")

        elif menu_choice == "8":
            print("Exiting Personal Spending Tracker.")
            break

        else:
            print("Invalid option. Please choose a number from 1 to 8.")


#closing teh connection to the database
connection.close()