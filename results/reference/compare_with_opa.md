# Python port compared with Open Policy Agent

| Version | Decisions compared | Different |
|---|---|---|
| corrected | 2,764,800 | 0 |
| lineage | 2,764,800 | 0 |
| taint | 2,764,800 | 0 |
| binding | 2,764,800 | 0 |
| owner | 2,764,800 | 0 |
| twoperson | 2,764,800 | 0 |
| freeze | 2,764,800 | 0 |
| validation | 2,764,800 | 0 |
| canary | 2,764,800 | 0 |
| rollback | 2,764,800 | 0 |
| levels | 2,764,800 | 0 |
| labelsreq | 2,764,800 | 0 |
| budget | 2,764,800 | 0 |
| restricted | 2,764,800 | 0 |
| earlier_policy | 2,764,800 | 0 |

Total: 41,472,000 decisions, 0 different.

## Every run of OPA

| Version | Asset | Decisions | Different | Permit | Escalate | Deny |
|---|---|---|---|---|---|---|
| corrected | finance.fct_revenue | 460,800 | 0 | 42,276 | 28,284 | 390,240 |
| corrected | finance.stg_orders | 460,800 | 0 | 42,276 | 28,284 | 390,240 |
| corrected | finance.orders_backup | 460,800 | 0 | 42,431 | 28,129 | 390,240 |
| corrected | mkt.stg_campaign_orders | 460,800 | 0 | 42,476 | 28,084 | 390,240 |
| corrected | mkt.customer_contacts | 460,800 | 0 | 14,783 | 55,777 | 390,240 |
| corrected | catalog.mkt.stg_campaign_orders | 460,800 | 0 | 42,476 | 28,084 | 390,240 |
| lineage | finance.fct_revenue | 460,800 | 0 | 42,276 | 28,284 | 390,240 |
| lineage | finance.stg_orders | 460,800 | 0 | 42,476 | 28,084 | 390,240 |
| lineage | finance.orders_backup | 460,800 | 0 | 42,431 | 28,129 | 390,240 |
| lineage | mkt.stg_campaign_orders | 460,800 | 0 | 42,476 | 28,084 | 390,240 |
| lineage | mkt.customer_contacts | 460,800 | 0 | 14,783 | 55,777 | 390,240 |
| lineage | catalog.mkt.stg_campaign_orders | 460,800 | 0 | 42,476 | 28,084 | 390,240 |
| taint | finance.fct_revenue | 460,800 | 0 | 43,020 | 30,420 | 387,360 |
| taint | finance.stg_orders | 460,800 | 0 | 43,020 | 30,420 | 387,360 |
| taint | finance.orders_backup | 460,800 | 0 | 43,197 | 30,243 | 387,360 |
| taint | mkt.stg_campaign_orders | 460,800 | 0 | 43,332 | 30,108 | 387,360 |
| taint | mkt.customer_contacts | 460,800 | 0 | 15,549 | 57,891 | 387,360 |
| taint | catalog.mkt.stg_campaign_orders | 460,800 | 0 | 43,332 | 30,108 | 387,360 |
| binding | finance.fct_revenue | 460,800 | 0 | 42,528 | 28,032 | 390,240 |
| binding | finance.stg_orders | 460,800 | 0 | 42,528 | 28,032 | 390,240 |
| binding | finance.orders_backup | 460,800 | 0 | 42,669 | 27,891 | 390,240 |
| binding | mkt.stg_campaign_orders | 460,800 | 0 | 42,696 | 27,864 | 390,240 |
| binding | mkt.customer_contacts | 460,800 | 0 | 24,237 | 46,323 | 390,240 |
| binding | catalog.mkt.stg_campaign_orders | 460,800 | 0 | 42,696 | 27,864 | 390,240 |
| owner | finance.fct_revenue | 460,800 | 0 | 42,396 | 28,164 | 390,240 |
| owner | finance.stg_orders | 460,800 | 0 | 42,396 | 28,164 | 390,240 |
| owner | finance.orders_backup | 460,800 | 0 | 42,431 | 28,129 | 390,240 |
| owner | mkt.stg_campaign_orders | 460,800 | 0 | 42,476 | 28,084 | 390,240 |
| owner | mkt.customer_contacts | 460,800 | 0 | 19,391 | 51,169 | 390,240 |
| owner | catalog.mkt.stg_campaign_orders | 460,800 | 0 | 42,476 | 28,084 | 390,240 |
| twoperson | finance.fct_revenue | 460,800 | 0 | 42,300 | 28,260 | 390,240 |
| twoperson | finance.stg_orders | 460,800 | 0 | 42,300 | 28,260 | 390,240 |
| twoperson | finance.orders_backup | 460,800 | 0 | 42,455 | 28,105 | 390,240 |
| twoperson | mkt.stg_campaign_orders | 460,800 | 0 | 42,500 | 28,060 | 390,240 |
| twoperson | mkt.customer_contacts | 460,800 | 0 | 14,807 | 55,753 | 390,240 |
| twoperson | catalog.mkt.stg_campaign_orders | 460,800 | 0 | 42,500 | 28,060 | 390,240 |
| freeze | finance.fct_revenue | 460,800 | 0 | 43,080 | 46,200 | 371,520 |
| freeze | finance.stg_orders | 460,800 | 0 | 43,080 | 46,200 | 371,520 |
| freeze | finance.orders_backup | 460,800 | 0 | 43,390 | 45,890 | 371,520 |
| freeze | mkt.stg_campaign_orders | 460,800 | 0 | 43,480 | 45,800 | 371,520 |
| freeze | mkt.customer_contacts | 460,800 | 0 | 15,742 | 73,538 | 371,520 |
| freeze | catalog.mkt.stg_campaign_orders | 460,800 | 0 | 43,480 | 45,800 | 371,520 |
| validation | finance.fct_revenue | 460,800 | 0 | 44,688 | 25,872 | 390,240 |
| validation | finance.stg_orders | 460,800 | 0 | 44,688 | 25,872 | 390,240 |
| validation | finance.orders_backup | 460,800 | 0 | 45,308 | 25,252 | 390,240 |
| validation | mkt.stg_campaign_orders | 460,800 | 0 | 45,488 | 25,072 | 390,240 |
| validation | mkt.customer_contacts | 460,800 | 0 | 17,660 | 52,900 | 390,240 |
| validation | catalog.mkt.stg_campaign_orders | 460,800 | 0 | 45,488 | 25,072 | 390,240 |
| canary | finance.fct_revenue | 460,800 | 0 | 42,276 | 28,284 | 390,240 |
| canary | finance.stg_orders | 460,800 | 0 | 42,276 | 28,284 | 390,240 |
| canary | finance.orders_backup | 460,800 | 0 | 42,446 | 28,114 | 390,240 |
| canary | mkt.stg_campaign_orders | 460,800 | 0 | 42,476 | 28,084 | 390,240 |
| canary | mkt.customer_contacts | 460,800 | 0 | 14,798 | 55,762 | 390,240 |
| canary | catalog.mkt.stg_campaign_orders | 460,800 | 0 | 42,476 | 28,084 | 390,240 |
| rollback | finance.fct_revenue | 460,800 | 0 | 42,648 | 27,912 | 390,240 |
| rollback | finance.stg_orders | 460,800 | 0 | 42,648 | 27,912 | 390,240 |
| rollback | finance.orders_backup | 460,800 | 0 | 42,958 | 27,602 | 390,240 |
| rollback | mkt.stg_campaign_orders | 460,800 | 0 | 43,048 | 27,512 | 390,240 |
| rollback | mkt.customer_contacts | 460,800 | 0 | 15,310 | 55,250 | 390,240 |
| rollback | catalog.mkt.stg_campaign_orders | 460,800 | 0 | 43,048 | 27,512 | 390,240 |
| levels | finance.fct_revenue | 460,800 | 0 | 63,816 | 20,856 | 376,128 |
| levels | finance.stg_orders | 460,800 | 0 | 63,816 | 20,856 | 376,128 |
| levels | finance.orders_backup | 460,800 | 0 | 64,206 | 20,466 | 376,128 |
| levels | mkt.stg_campaign_orders | 460,800 | 0 | 64,296 | 20,376 | 376,128 |
| levels | mkt.customer_contacts | 460,800 | 0 | 22,734 | 61,938 | 376,128 |
| levels | catalog.mkt.stg_campaign_orders | 460,800 | 0 | 64,296 | 20,376 | 376,128 |
| labelsreq | finance.fct_revenue | 460,800 | 0 | 56,616 | 38,424 | 365,760 |
| labelsreq | finance.stg_orders | 460,800 | 0 | 56,616 | 38,424 | 365,760 |
| labelsreq | finance.orders_backup | 460,800 | 0 | 56,830 | 38,210 | 365,760 |
| labelsreq | mkt.stg_campaign_orders | 460,800 | 0 | 56,920 | 38,120 | 365,760 |
| labelsreq | mkt.customer_contacts | 460,800 | 0 | 19,966 | 75,074 | 365,760 |
| labelsreq | catalog.mkt.stg_campaign_orders | 460,800 | 0 | 56,920 | 38,120 | 365,760 |
| budget | finance.fct_revenue | 460,800 | 0 | 43,884 | 64,116 | 352,800 |
| budget | finance.stg_orders | 460,800 | 0 | 43,884 | 64,116 | 352,800 |
| budget | finance.orders_backup | 460,800 | 0 | 44,349 | 63,651 | 352,800 |
| budget | mkt.stg_campaign_orders | 460,800 | 0 | 44,484 | 63,516 | 352,800 |
| budget | mkt.customer_contacts | 460,800 | 0 | 16,701 | 91,299 | 352,800 |
| budget | catalog.mkt.stg_campaign_orders | 460,800 | 0 | 44,484 | 63,516 | 352,800 |
| restricted | finance.fct_revenue | 460,800 | 0 | 42,276 | 28,284 | 390,240 |
| restricted | finance.stg_orders | 460,800 | 0 | 42,276 | 28,284 | 390,240 |
| restricted | finance.orders_backup | 460,800 | 0 | 42,431 | 28,129 | 390,240 |
| restricted | mkt.stg_campaign_orders | 460,800 | 0 | 42,476 | 28,084 | 390,240 |
| restricted | mkt.customer_contacts | 460,800 | 0 | 42,431 | 28,129 | 390,240 |
| restricted | catalog.mkt.stg_campaign_orders | 460,800 | 0 | 42,476 | 28,084 | 390,240 |
| earlier_policy | finance.fct_revenue | 460,800 | 0 | 42,756 | 37,884 | 380,160 |
| earlier_policy | finance.stg_orders | 460,800 | 0 | 42,756 | 37,884 | 380,160 |
| earlier_policy | finance.orders_backup | 460,800 | 0 | 43,620 | 37,020 | 380,160 |
| earlier_policy | mkt.stg_campaign_orders | 460,800 | 0 | 43,680 | 36,960 | 380,160 |
| earlier_policy | mkt.customer_contacts | 460,800 | 0 | 15,972 | 64,668 | 380,160 |
| earlier_policy | catalog.mkt.stg_campaign_orders | 460,800 | 0 | 43,680 | 36,960 | 380,160 |
