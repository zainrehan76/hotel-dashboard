# Hotel Booking Demand Dashboard

## Run
    pip install -r requirements.txt
    streamlit run app.py

## Dataset
- File: `data/hotels.csv` (119,390 rows, 32 columns)
- Source: https://github.com/rfordatascience/tidytuesday/tree/main/data/2020/2020-02-11
- Original authors: Antonio, de Almeida and Nunes, "Hotel booking demand datasets", Data in Brief, 2019
- License: CC BY 4.0 (original article)

## Cleaning
- Removed 31,994 exact duplicate rows. There is no booking ID, so some may be real group bookings.
- Treated "NULL" and "Undefined" as missing; filled text gaps with "Unknown" and numeric gaps with the median.
- Built `arrival_date` from year, month and day.
- Removed average daily rates (ADR) below 0 or above 1000.

## Findings (before duplicate removal unless noted)
- City hotel cancellation rate is 41.7%, resort hotel 27.8%.
- Cancellations rise with lead time: 9.6% within a week, 67.7% beyond a year.
- Average ADR peaks in August (about 140) and is lowest in January (about 70).
- Non-refundable bookings show 99.4% cancellation, which is unexpected and needs care.
- Removing duplicates lowers the overall cancellation rate from 37.0% to 27.5%.

## My interpretation
 ..
