# Note

user: adhoc_user
pass: 74d1444d589e7c15

prod heimdall api token: iserve-07201ccbdf169f9a3068525f2ceedf9028c3c2540d64a9b366347ed08113b5f4

7a7b35b5d1fb6d1a41763d035edd97f9df987f44



New endpoints (7)
#	Endpoint	For tool(s)
1	GET /api/v8/promotions	NEW-001
2	GET /api/v8/promotions/baseline	NEW-034
3	GET /api/v8/promotions/:id/lift	NEW-014 and NEW-037 (shared)
4	GET /api/v8/promotions/:id/deal_health	NEW-068
5	GET /api/v8/buybox/seller_daily	NEW-054
6	POST plan snapshot (save)	NEW-032
7	GET plan snapshot (compare)	NEW-032
Change to an existing endpoint (1)
#	Endpoint	For tool
8	GET /api/v8/jbp/metrics_chart_data gets an optional deviation_threshold	NEW-063



https://github.com/patterninc/pi-toolsmith/pull/2936
https://github.com/patterninc/iserve/pull/9375
