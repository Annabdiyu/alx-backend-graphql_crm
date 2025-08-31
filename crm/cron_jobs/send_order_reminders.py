#!/usr/bin/env python3
import sys
import os
import datetime
from gql import gql, Client
from gql.transport.requests import RequestsHTTPTransport

# GraphQL endpoint
GRAPHQL_ENDPOINT = "http://localhost:8000/graphql"

# Log file path
LOG_FILE = "/tmp/order_reminders_log.txt"

def main():
    try:
        # Setup GraphQL client
        transport = RequestsHTTPTransport(
            url=GRAPHQL_ENDPOINT,
            verify=True,
            retries=3,
        )
        client = Client(transport=transport, fetch_schema_from_transport=True)

        # Calculate last 7 days
        today = datetime.date.today()
        week_ago = today - datetime.timedelta(days=7)

        # GraphQL query
        query = gql(
            """
            query GetPendingOrders($startDate: Date!, $endDate: Date!) {
                orders(orderDate_Gte: $startDate, orderDate_Lte: $endDate, status: "PENDING") {
                    id
                    customer {
                        email
                    }
                    orderDate
                }
            }
            """
        )

        # Execute query
        params = {"startDate": str(week_ago), "endDate": str(today)}
        result = client.execute(query, variable_values=params)

        orders = result.get("orders", [])

        # Append to log file
        with open(LOG_FILE, "a") as f:
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            for order in orders:
                log_line = f"[{timestamp}] Order ID: {order['id']}, Email: {order['customer']['email']}\n"
                f.write(log_line)

        print("Order reminders processed!")

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)

if __name__ == "__main__":
    main()
