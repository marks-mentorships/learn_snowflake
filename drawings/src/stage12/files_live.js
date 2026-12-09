// size: 2000x1100
// out: images/stage12/iceberg_tables/files_live.png
// Reader gets: EXTERNAL_VOLUME = 'SNOWFLAKE_MANAGED' keeps the Iceberg files in storage Snowflake provides, with no volume to create, fail-safe for permanent tables and the storage billed by Snowflake, while your own volume on S3, GCS or Azure needs setup, has no fail-safe and is billed by your cloud.
text("CATALOG = 'SNOWFLAKE' in both",1000,90,44);
highlight(60,150,900,730);                    // the choice the exercise makes
rect(60,150,900,730,{strokeWidth:2.8});
text("EXTERNAL_VOLUME = 'SNOWFLAKE_MANAGED'",510,225,34);
cyl(250,290,520,220);
text('Snowflake storage',510,470,40);
text('the exercise uses this',510,580,38);
lines(['no setup: not an object,','no CREATE EXTERNAL VOLUME','fail-safe for permanent tables','Snowflake bills the storage'],510,660,36,56,'middle');
rect(1040,150,900,730,{strokeWidth:2.8,strokeDasharray:'14 12'});
text("EXTERNAL_VOLUME = '<your volume>'",1490,225,34,'middle',GREY);
cyl(1230,290,520,220,{strokeDasharray:'14 12'});
text('your storage',1490,470,40,'middle',GREY);
text('S3, GCS or Azure',1490,580,36,'middle',GREY);
lines(['you create a volume,','with a role and a bucket','no fail-safe: you protect the files','your cloud provider bills it'],1490,660,36,56,'middle',GREY);
text('transient Iceberg tables work only on Snowflake storage',1000,970,38,'middle',BLUE);
signature();
