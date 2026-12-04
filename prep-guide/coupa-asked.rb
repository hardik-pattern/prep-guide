sql> SELECT * FROM runners;
+----+--------------+
| id | name         |
+----+--------------+
|  1 | John Doe     |
|  2 | Jane Doe     |
|  3 | Alice Jones  |
|  4 | Bobby Louis  |
|  5 | Lisa Romero  |
+----+--------------+

sql> SELECT * FROM races;
+----+----------------+-----------+
| id | event          | winner_id |
+----+----------------+-----------+
|  1 | 100 meter dash |  2        |
|  2 | 500 meter dash |  3        |
|  3 | cross-country  |  2        |
|  4 | triathalon     |  NULL     |
+----+----------------+-----------+

SELECT * FROM runners WHERE id NOT IN (SELECT winner_id FROM races) - 1,4,5



Online Bookstore Platform
You are tasked with designing the backend architecture for an Online Bookstore Platform.
The platform aims to provide users with the ability to browse books, manage their personal collections,
place orders, and receive recommendations. Additionally, the system should support administrative functions such as inventory management,
order processing, and reporting.

Requirements:
User Management:

Users can register, log in, and manage their profiles.
Users can maintain a personal collection of favorite books.
Catalog Management:

The system maintains a catalog of books with details like title, author, ISBN, price, and stock quantity.
Administrators can add, update, or remove books from the catalog.
Ordering System:

Users can place orders for one or multiple books.
The system should handle order creation, payment processing, and order status tracking (e.g., Pending, Shipped, Delivered).
Inventory Management:

The system tracks stock levels for each book.
Automatically update stock quantities upon order placement and fulfillment.
Notify administrators when stock levels fall below a predefined threshold.
Recommendation Engine:

Provide personalized book recommendations to users based on their browsing history and personal collections.
Reporting:

Generate reports on sales, inventory levels, and user activity for administrative purposes.
Constraints:
Scalability: The system should handle high traffic during peak times (e.g., holiday seasons).
Performance: Ensure low latency for user-facing operations like browsing and ordering.
Security: Protect user data, ensure secure payment processing, and safeguard administrative functionalities.
Maintainability: The architecture should support easy updates and feature additions.


Iam - authentication and auth management
Library - books related data, likes, comments, reviews
Inventory - To maintain inventory
Cart

Order
payment
Report
Notification
activity

Single Databases not reccomended.



Imagine that the Online Bookstore Platform is expanding to include pre-orders for upcoming book releases.
Pre-orders should allow users to reserve books that are not yet released, handle payment processing upon release, and update inventory accordingly.
How would you incorporate this new feature into your existing DDD-based architecture?
Describe the steps and any modifications to services that would be necessary.

Introduce type of order - order - pre-order add an intermidaite service to reserve inventory for the order.

Suppose the Online Bookstore Platform is deployed using a microservices architecture, with each bounded context as an independent service.
During high traffic periods, you notice that the Inventory Management Service occasionally shows inconsistent stock levels, leading to overselling of certain books.
How would you use DDD principles to diagnose and resolve this issue?