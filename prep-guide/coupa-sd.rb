Purchase Order Table: Stores details about each purchase order.

Purchase Order Change Table: Records any changes made to purchase orders.

Contracts Table: Keeps track of contracts between buyers and suppliers.

Contract Amendment Table: Records changes to contracts.

Supplier Table: Contains information about suppliers.

At any given time, the latest Contract is the latest amendment for given contract. and same for Purchase order, its latest purchase order change.



Relationships:



Each purchase order links to a contract through the supplier.



Changes to a purchase order should optionally trigger a change in the related contract,

so we need to keep track of those amendments triggered by PO change



To implement the new feature:



We may update our database tables and models, adjust/create controllers and services to handle the new logic.

We may need to create or modify APIs to support the feature.



contract , contact amendment,

purchase order , purchase order change

supplier


purchase order

id, supplier_id, contract_id

                  1, contract
                  1, contractOrderAmendment

PurchaseOrderChange

id, supplier_id, purchase_order_id, contract_ame



Contract

id, fields

contract_amendmemnt
id, contract_id, other


contract_purchase_order

contract_amendment_id, pruchase_order_change_id


controller
Procurement::CreatePurchaseOrder -> parameters -> contract_id, current_user, details about purchase order

Procurement::PurchaseOrderChange ->

Service
Contract::ValidateContract -> contract_id, current_user
Conrtact::AmendContract -> contract_id, other_details
