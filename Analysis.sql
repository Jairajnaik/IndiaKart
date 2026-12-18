-- 01 Monthly GMV and growth
WITH m AS (SELECT month,count(*) orders,sum(final_amount) gmv FROM orders GROUP BY month)
SELECT *,100.0*(gmv/lag(gmv) OVER(ORDER BY month)-1) growth_pct FROM m ORDER BY month;
-- 02 Delivered category mix
SELECT category,sum(total_price) revenue,100*sum(total_price)/sum(sum(total_price)) OVER() share_pct FROM order_items JOIN orders USING(order_id) WHERE status='Delivered' GROUP BY category ORDER BY revenue DESC;
-- 03 Customer segments
WITH a AS (SELECT customer_id,count(*) frequency,sum(final_amount) spend,max(order_date) latest FROM orders WHERE status='Delivered' GROUP BY customer_id)
SELECT segment,count(*) customers,avg(total_spent) clv,avg(coalesce(frequency,0)) orders_per_customer,sum(spend)/sum(frequency) aov,avg(julianday((SELECT max(order_date) FROM orders))-julianday(latest)) days_since_last FROM customers LEFT JOIN a USING(customer_id) GROUP BY segment;
-- 04 Payment mix
SELECT payment_method,count(*) attempts,sum(status='Failed') failures,100.0*avg(status='Failed') failure_pct FROM payments GROUP BY payment_method ORDER BY attempts DESC;
-- 05 Request exposure on delivered orders containing category
WITH a AS (SELECT DISTINCT category,order_id FROM order_items)
SELECT category,count(*) delivered,count(return_id) requests,100.0*count(return_id)/count(*) exposure_pct FROM a JOIN orders USING(order_id) LEFT JOIN returns USING(order_id) WHERE status='Delivered' GROUP BY category ORDER BY exposure_pct DESC;
-- 06 Top products
SELECT product_id,product_name,sum(total_price) revenue,sum(quantity) units FROM order_items JOIN orders USING(order_id) WHERE status='Delivered' GROUP BY product_id,product_name ORDER BY revenue DESC LIMIT 10;
-- 07 Geographic performance
SELECT state,count(*) orders,sum(final_amount) gmv,sum(CASE WHEN status='Delivered' THEN final_amount ELSE 0 END) revenue FROM orders GROUP BY state ORDER BY orders DESC;
-- 08 Warehouse stock
SELECT warehouse_location,status,count(*) skus,sum(quantity_available) units,sum(total_inventory_value) inventory_value FROM inventory GROUP BY warehouse_location,status;
-- 09 Supplier performance
WITH sales AS (SELECT product_id,sum(total_price) revenue FROM order_items JOIN orders USING(order_id) WHERE status='Delivered' GROUP BY product_id)
SELECT supplier_id,supplier_name,s.rating,count(product_id) products,sum(coalesce(revenue,0)) revenue FROM suppliers s LEFT JOIN products USING(supplier_id) LEFT JOIN sales USING(product_id) GROUP BY supplier_id,supplier_name,s.rating ORDER BY revenue DESC;
-- 10 Registration cohorts
SELECT substr(registration_date,1,7) cohort,count(*) customers FROM customers GROUP BY cohort ORDER BY cohort;
-- 11 Channel performance
SELECT channel,count(*) orders,sum(final_amount) gmv,avg(CASE WHEN status='Delivered' THEN final_amount END) aov,100*avg(status='Cancelled') cancel_pct FROM orders GROUP BY channel;
-- 12 Festive window
SELECT substr(month,1,4) year,count(*) orders,sum(final_amount) gmv FROM orders WHERE substr(month,6) IN ('10','11') GROUP BY year;
-- 13 KPI reconciliation
SELECT sum(final_amount) gmv,sum(CASE WHEN status='Delivered' THEN final_amount END) revenue,avg(CASE WHEN status='Delivered' THEN final_amount END) aov,100*avg(status='Cancelled') cancel_pct,100.0*(SELECT count(*) FROM returns)/sum(status='Delivered') request_ratio,(SELECT 100*avg(status='Failed') FROM payments) failed_pct,(SELECT 100*avg(status='In Stock') FROM inventory) fill_pct FROM orders;
-- 14 City demand
SELECT city,state,count(*) orders,sum(final_amount) gmv FROM orders GROUP BY city,state ORDER BY orders DESC;
-- 15 Request reconciliation
SELECT status,count(*) orders,count(return_id) requests FROM orders LEFT JOIN returns USING(order_id) GROUP BY status;
