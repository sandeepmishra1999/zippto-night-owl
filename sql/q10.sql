select count(*) duplicate_rows_removed, sum((order_id like '%-R')::int) of_which_refund_rows, sum(is_test::int) of_which_test_rows
from typed where rn > 1
