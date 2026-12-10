// size: 2000x1250
// out: images/stage16/model_registry_and_experiments/script_to_registry.png
// Reader gets: register_model.py runs in its own uv environment, fits a scikit-learn model on the daily totals, stores it as ORDER_MODEL in the Registry with a new version each run, and records one run with its parameter and metrics in ORDER_EXPERIMENT.
const ty=frame(60,90,820,600,'terminal','your laptop');
lines(['uv run --script','  exercises/stage16/','  register_model.py'],95,ty+75,36,52,'start');
lines(['own environment:','snowflake-ml-python,','scikit-learn, pandas'],95,ty+250,34,48,'start',GREY);
lines(['LinearRegression on','ORDERS and DAY_NUM'],95,ty+425,34,48,'start');
arrow([[890,260],[960,255],[1030,260]],{strokeWidth:3.2});
highlight(1030,90,920,250);
rect(1050,110,880,210,{strokeWidth:2.8});
text('ORDER_MODEL',1490,175,44);
text('Registry.log_model, WAREHOUSE target',1490,235,34,'middle',GREY);text('a new version name on every run',1490,285,34,'middle',GREY);
arrow([[890,500],[960,520],[1030,540]],{strokeWidth:3.2});
rect(1050,420,880,230,{strokeWidth:2.6});
text('ORDER_EXPERIMENT',1490,485,44);
text('one run per script run',1490,545,34,'middle',GREY);text('log_param model, log_metric r2 and mse',1490,595,34,'middle',GREY);
text('Machine learning > Models',1490,372,34,'middle',GREY);
line(60,730,1940,726,{strokeWidth:2,strokeDasharray:'12 14'});
text('SHOW MODELS',60,820,40,'start');text('versions lists every version',60,875,34,'start',GREY);
text('SHOW EXPERIMENTS',1060,820,40,'start');text('runs lists every run name',1060,875,34,'start',GREY);
text('a second run adds a new version and a new run',60,1000,38,'start',BLUE);
text('catch-up 16 cannot run Python: run the script again to get both back',60,1065,36,'start',GREY);
text('python register_model.py fails: the package lives only in the uv environment',60,1125,36,'start',GREY);
signature();
