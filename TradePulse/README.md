# TradePulse

## Real-Time Order Book and Trade Matching Engine

TradePulse is a Python-based console trading application developed for the Hexaware foundation training capstone.

## Technologies

- Python 3.13
- SQL Server
- pyodbc
- Object-oriented programming
- Multithreading
- ThreadPoolExecutor
- unittest
- Git and GitHub

## Features

- Limit and market orders
- Price-time priority matching
- Partial and complete order execution
- Order cancellation and modification
- Instrument suspension and resumption
- Concurrent order processing
- Live order book dashboard
- Trade history
- Trading analytics
- SQL Server persistence
- Transaction management
- Latency measurement

## Database

Database name: TradePulseDB

Tables:

- Trader
- Instrument
- Order
- Trade
- PriceLevel

Execute database/schema.sql followed by database/sample_data.sql on a fresh database.

## Installation

Install dependencies:

`python -m pip install -r requirements.txt`

Configure config.ini using config.example.ini.

## Execution

Test database connection:

`python -m main.test_connection`

Run Sprint 2:

`python -m main.domain_demo`

Run Sprint 3:

`python -m main.sprint3_demo`

Run the final application:

`python -m main.main_module`

## Testing

Run all unit tests:

`python -m unittest discover -s tests -v`

Run the latency benchmark:

`python -m unittest tests.test_latency -v`

## Sprint Summary

Sprint 1: Database design and sample data.

Sprint 2: Entity classes, abstraction, inheritance, encapsulation and polymorphism.

Sprint 3: Service interface, custom exceptions, analytics and concurrent programming.

Sprint 4: Database connectivity, persistence, console dashboard and integration testing.

## Performance Target

Process a simulated stream of 1,000 orders per second across 20 instruments with every order completing below 200 milliseconds.

Actual performance must be measured and recorded during testing.

## Limitations

TradePulse is an educational trading simulation, not a production exchange. It assumes one application instance manages the database and treats resting orders as day orders.

## Developed By

Aravind Adityaa M.