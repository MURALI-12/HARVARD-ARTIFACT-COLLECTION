import mysql.connector as c

connection = c.connect(
    host="127.0.0.1",
    user="root",
    password="001200",
    auth_plugin='mysql_native_password',
    database='harvardartifact_collection'
)
cursor =connection.cursor()

create_artifact_metadata_table ="CREATE TABLE artifact_metadata (id INT PRIMARY KEY,title TEXT,culture TEXT,period TEXT,century TEXT, medium TEXT, dimensions TEXT, description TEXT,department TEXT,classification TEXT,accessionyear INT,accessionmethod TEXT)"

create_artifact_metadata_media_table="CREATE TABLE artifact_media(objectid INT,imagecount INT,mediacount INT,colorcount INT,rank_1 INT,datebegin INT,dateend INT,FOREIGN KEY(objectid) REFERENCES artifact_metadata(id))"

create_artifact_metadata_color_table="CREATE TABLE artifact_colors(objectid INT,color TEXT,spectrum TEXT,hue TEXT,percent REAL,css3 TEXT,FOREIGN KEY (objectid) REFERENCES artifact_metadata(id))"

cursor.execute(create_artifact_metadata_table)
cursor.execute(create_artifact_metadata_color_table)
cursor.execute(create_artifact_metadata_media_table)


connection.commit()
cursor.close()
connection.close()

