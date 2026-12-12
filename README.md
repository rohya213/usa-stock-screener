# Main objective
im working on a personal project to create a visualisation tool (analytical engine) that uses data from usaspending.gov api endpoints (and another website that provides stock market data) to see how company's stock price reacts to the newly gov funding obligations (contracts, grants etc)

Topic qn rephrased:
Does new government funding obligations of an award (initial base award) correspond to a measurable stock market reaction?
- Given a company's government contract activity, historical stock performance and current market sentiment, what useful information can we derive to help an investor evaluate that company?

types of funding obligations >> rolled-up parent contracts, grants, loans, subsidies

# Next
- create github project repo ✅
---------------------------------------------------------------------
12/12 346pm
- currently revised my first end product of the project (create an analytical engine; brain of the tool) that can help users evaluate a company ✅
- finished making the data extraction pipeline (extract a small sample of data from the trans endpoint for testing first before more data handling) ✅
- should separate the unexpected ceiling increases (using award type) from the "extraction" pipeline 🔄
- continue building the working pipeline after answering the QNS
    - recipient mapping ticker next (yfinance - load stock prices, ttm, volume etc) 🔄
    - set a practical threshold for the Materiality filter metrics (at what % of the ratio is considered a big win etc.)
        (trans / ttm rev and trans / mrkt cap) 🔄

# next time
clean the raw data and continue data processing before doing further data analysis in sql server (create tables, create metrics)

WHAT DOES THIS MEAN? ✅
- Should you keep the Award step?
Yes, if you care about award-level ceilings, cumulative totals, or period of performance (Award Amount, Total Outlays, Start Date, End Date), because spending_by_transaction only exposes individual modification obligations (Transaction Amount) and Action Date. If you only need individual obligation events and modification history, you can skip spending_by_award and pass filters directly to spending_by_transaction.

award type codes (A,B,C,D)
----------------------------------------------------------------------

# B4 the main proj...
- Build a working contract data pipeline b4 accomodating more data (expand from the working pipeline >> as python scripts)🔄 
    1) retrieve 100-500 contract records (spending by transactions/awards?)
    2) clean the data and save to csv (preprocess.py)
    3) create company mapping file (what is this?)
        - recipient names
        - parent companies
        - ticker symbols
    4) Retrieve historical stock prices for 5-10 mapped companies
    5) Create database schema and load the datasets (load_to_ssms.py)
    6) SQL queries to join contracts to companies and (rank contract obligations??) 
    7) Cal the first 5-day stock returns for a handful of contract events

# Steps for the main proj...
1) END PRODUCT (rough sketch and description)✅

2) DB SCHEMA DESIGN (researching how to do it) 🔄
    - create a db schema (sql server)
    - tables with cols >> apply the constraints and dtype (primary key and for key) >> define relationships between the table (claude)
    - research, prepare and extract the necessary fields for the end product
    - visualize by sketching an ERD
    - create a database in sql too

3) fix the python ETL pipeline script (fetch [from api] clean and load to sql server) >> company name to stock ticker mapping script etc.

4) BACK-END API layer (python) >> req data from sql server w/o exposing db credentials
    - choose api framework
    - create endpoints

5) front-end UI (tbc) / visualisation tool (tableau)


# in ssms
- refresh memory of sql data relationships (1-1, 1-n, m-n); primary and foreign key 
- join based on which col?
- refreshing mem on sql
- optimize etl script 
- automate the pipeline (main.py is root)
- find out what the schema folder should be for