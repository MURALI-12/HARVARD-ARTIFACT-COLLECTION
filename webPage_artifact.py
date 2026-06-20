import streamlit as st
import mysql.connector as connect
import pandas as pd
import requests as R

if "metadata" not in st.session_state:
    st.session_state.metadata = []
    st.session_state.color = []
    st.session_state.media = []
    st.session_state.metadata_keys = []
    st.session_state.color_keys = []
    st.session_state.media_keys = []
    st.session_state.option =[]
    st.session_state.connection= None
    st.session_state.cursor= None


def request_response_objectData(option):
    object_url = "https://api.harvardartmuseums.org/object"
    apiKey = "0cf010ee-8e6e-4036-aa10-073952cd5816"

    metadata = []
    color = []
    media = []

    for page in range(1, 26):
        params = {
            "apikey": apiKey,
            "size": 100,
            "page": page,
            "classification": option
        }
        response = R.get(object_url, params=params)
        data_json = response.json()

        for i in data_json.get("records", []):
            objectid = i.get("id")

            metadata.append({
                "id": i.get("id"),
                "title": i.get("title"),
                "culture": i.get("culture"),
                "period": i.get("period"),
                "century": i.get("century"),
                "medium": i.get("medium"),
                "dimensions": i.get("dimensions"),
                "description": i.get("description"),
                "department": i.get("department"),
                "classification": i.get("classification"),
                "accessionyear": i.get("accessionyear"),
                "accessionmethod": i.get("accessionmethod")
            })

            media.append({
                "objectid": objectid,
                "imagecount": i.get("imagecount"),
                "mediacount": i.get("mediacount"),
                "colorcount": i.get("colorcount"),
                "rank_1": i.get("rank"),
                "datebegin": i.get("datebegin"),
                "dateend": i.get("dateend")
            })

            for clr in i.get("colors", []):
                color.append({
                    "objectid": objectid,
                    "color": clr.get("color"),
                    "spectrum": clr.get("spectrum"),
                    "hue": clr.get("hue"),
                    "percent": clr.get("percent"),
                    "css3": clr.get("css3")
                })

    return metadata, color, media

def extract_keys(metadata, color, media):
    metadata_keys = list(metadata[0].keys()) if metadata else []
    color_keys = list(color[0].keys()) if color else []
    media_keys = list(media[0].keys()) if media else []
    return metadata_keys, color_keys, media_keys

def display_data(metadata, color, media):
    col1, col_div1, col2, col_div2, col3 = st.columns([1, 0.05, 1, 0.05, 1])

    with col1:
        st.subheader(":file_folder: META DATA")
        st.write(metadata)

    with col_div1:
        st.markdown("<div style='border-left:2px solid gray;height:100%;'></div>", unsafe_allow_html=True)

    with col2:
        st.subheader(":movie_camera: MEDIA")
        st.write(media)

    with col_div2:
        st.markdown("<div style='border-left:2px solid gray;height:100%;'></div>", unsafe_allow_html=True)

    with col3:
        st.subheader(":art: COLORS")
        st.write(color)

def databaseConnection(metadata, color, media, metadata_keys, color_keys, media_keys,option):
    connection =connect.connect(
        host="localhost",
        user="root",
        password="001200",
        database="HarvardArtifact_Collection",
        auth_plugin='mysql_native_password'
    )
    cursor = connection.cursor()

    values_metaData = []
    for m in metadata:
        row = []
        for k in metadata_keys:
            row.append(m.get(k))
        values_metaData.append(tuple(row))

    values_media = []
    for m in media:
        row = []
        for k in media_keys:
            row.append(m.get(k))
        values_media.append(tuple(row))

    values_colors = []
    for c in color:
        row = []
        for k in color_keys:
            row.append(c.get(k))
        values_colors.append(tuple(row))


    insert_meta = f"INSERT IGNORE INTO artifact_metadata({','.join(metadata_keys)}) VALUES ({','.join(['%s']*len(metadata_keys))})"
    insert_media = f"INSERT IGNORE INTO artifact_media({','.join(media_keys)}) VALUES ({','.join(['%s']*len(media_keys))})"
    insert_color = f"INSERT IGNORE INTO artifact_colors({','.join(color_keys)}) VALUES ({','.join(['%s']*len(color_keys))})"
    cursor.executemany(insert_meta, values_metaData)
    cursor.executemany(insert_media, values_media)
    cursor.executemany(insert_color, values_colors)
    
    print(option,"DATA ALREADY EXISTS")

    connection.commit()

    df_metadata = pd.read_sql("SELECT * FROM artifact_metadata", connection)
    df_media = pd.read_sql("SELECT * FROM artifact_media", connection)
    df_color = pd.read_sql("SELECT * FROM artifact_colors", connection)

    

    return df_metadata, df_media, df_color,connection,cursor

def display_query_output(option_query,connection,cursor):
    query =""
    if option_query =="List all artifacts from the 11th century belonging to Byzantine culture":
        query = "SELECT title,culture,century FROM artifact_metadata WHERE century ='11th century' AND culture = 'Byzantine'"

    elif option_query =="What are the unique cultures represented in the artifacts?":
        query = "SELECT DISTINCT culture as unique_cultures FROM artifact_metadata"

    elif option_query =="List all artifacts from the Archaic Period":
        query ="select title,period from artifact_metadata where period='Archaic Period'"

    elif option_query =="List artifact titles ordered by accession year in descending order":
        query ="select title,accessionyear from artifact_metadata order by accessionyear desc"

    elif option_query =="How many artifacts are there per department?":
        query ="select count(title) as count,department from artifact_metadata group by department"

    elif option_query =="Which artifacts have more than 3 images?":
        query ="select objectid from artifact_media where imagecount > 3"

    elif option_query =="What is the average rank of all artifacts?":
        query ="select avg(rank_1) as average_rank from artifact_media"

    elif option_query =="Which artifacts have a higher mediacount than colorcount?":
        query ="select objectid from artifact_media where mediacount > colorcount"

    elif option_query =="List all artifacts created between 1500 and 1600":
        query ="select objectid from artifact_media where datebegin=1500 and dateend=1600"

    elif option_query =="How many artifacts have no media files?":
        query ="select objectid from artifact_media where mediacount=0"

    elif option_query =="What are all the distinct hues used in the dataset?":
        query ="select distinct(hue) as distinct_hues from artifact_colors"

    elif option_query =="What are the top 5 most used colors by frequency?":
        query ="select color,count(*) as frequency from artifact_colors group by color  order by frequency desc limit 5"

    elif option_query =="What is the average coverage percentage for each hue?":
        query ="SELECT hue, AVG(percent) AS average_coverage FROM artifact_colors GROUP BY hue"

    elif option_query =="List all colors used for a given artifact ID":
        query ="select objectid,color from artifact_colors where objectid=1428"

    elif option_query =="What is the total number of color entries in the dataset?":
        query ="select color,count(*) as color_entries from artifact_colors group by color" 

    elif option_query =="List artifact titles and hues for all artifacts belonging to the Byzantine culture":
        query ="select md.title,c.hue,md.culture from artifact_metadata md inner join artifact_colors c on md.id=c.objectid where culture= 'Byzantine' "

    elif option_query =="List each artifact title with its associated hues":
        query ="select md.title,group_concat(c.hue separator ',') as hues from artifact_metadata md inner join artifact_colors c on md.id=c.objectid group by title"

    elif option_query =="Get artifact titles, cultures, and media ranks where the period is not null":
        query ="select md.title,md.culture,me.rank_1,md.period from artifact_metadata md inner join artifact_media me on md.id = me.objectid where md.period is not null"

    elif option_query=="Find artifact titles ranked in the top 10 that include the color hue Grey" :
        query ="select distinct md.title,me.rank_1,co.hue from artifact_metadata md inner join artifact_media me on md.id = me.objectid inner join artifact_colors co on me.objectid = co.objectid where co.hue ='grey' order by me.rank_1 limit 10"
    elif option_query=="How many artifacts exist per classification, and what is the average media count for each?":
        query ="select classification,count(md.title) as artifact_count,avg(me.mediacount) as artifact_average_media_count from artifact_metadata md inner join artifact_media me on md.id=me.objectid group by md.classification"
    elif option_query=="List all artifact along with thier classification name,culture,period and hue sort by classification name":
        query ="select md.title,md.classification,md.culture,md.period,co.hue from artifact_metadata md inner join artifact_media me on md.id=me.objectid  inner join artifact_colors co on me.objectid = co.objectid order by md.classification"
    elif option_query=="Select classification and valid if it has hue as green":
        query="select md.classification from artifact_metadata md where exists (select co.hue from artifact_colors co where md.id=co.objectid and  co.hue ='green')"
    elif option_query=="Select clasiification name starting with s":
        query ="select classification from artifact_metadata where classification like 's%'"
    elif option_query=="select hue  that does not start with g and ends with n without duplication":
        query ="select distinct hue from artifact_colors where hue not like 'g%n'"
    else:
        query ="select min(rank_1) as topper from artifact_media " 
            
     

    return pd.read_sql(query,connection)


def main():
    st.markdown("""
    <style>
        .stApp {
            background-color: #fff5ee;
        }
    </style>
""", unsafe_allow_html=True)
    
    st.markdown(
        "<h2 style='text-align: center; color: red;'>🏛️ HARVARD ARTIFACT COLLECTION 🖼️</h2>",
        unsafe_allow_html=True
    )
    st.divider()
    

    tab1, tab2, tab3 = st.tabs([":mag_right: REQUEST RECORDS", " :card_file_box: SQL INSERTION", ":memo: SQL QUERIES"])

    with tab1:
        option = st.selectbox(
            "SELECT CLASSIFICATION TO COLLECT ARTIFACTS RECORDS",
            ("Accessories (non-art)", "Photographs", "Drawings", "Prints", "Paintings", "Sculpture", "Coins", "Vessels", "Textile Arts", "Archival Material", "Fragments", "Manuscripts", "Seals", "Straus Materials"),
            index=None,
            placeholder="Select Classification Name"
        )
        
        
        if st.button("COLLECT DATA :receipt:") and option:

            metadata, color, media = request_response_objectData(option)
            metadata_keys, color_keys, media_keys = extract_keys(metadata, color, media)

            st.session_state.metadata = metadata
            st.session_state.color = color
            st.session_state.media = media
            st.session_state.metadata_keys = metadata_keys
            st.session_state.color_keys = color_keys
            st.session_state.media_keys = media_keys
            st.session_state.option = option

            display_data(metadata, color, media)

    with tab2:
        if st.button("INSERT DATA :card_file_box:"):
            df_metadata, df_media, df_color,connection,cursor = databaseConnection(
                st.session_state.metadata,
                st.session_state.color,
                st.session_state.media,
                st.session_state.metadata_keys,
                st.session_state.color_keys,
                st.session_state.media_keys,st.session_state.option
                
            )
            st.session_state.connection = connection
            st.session_state.cursor = cursor
            st.subheader(":file_folder: Artifact Metadata")
            st.dataframe(df_metadata)

            st.subheader(":camera: Artifact Media")
            st.dataframe(df_media)

            st.subheader(":art: Artifact Colors")
            st.dataframe(df_color)
            

    with tab3:
        option_query = st.selectbox("SELECT QUERY TO EXECUTE",
            
            (
    "List all artifacts from the 11th century belonging to Byzantine culture",
    "What are the unique cultures represented in the artifacts?",
    "List all artifacts from the Archaic Period",
    "List artifact titles ordered by accession year in descending order",
    "How many artifacts are there per department?",
    "Which artifacts have more than 3 images?",
    "What is the average rank of all artifacts?",
    "Which artifacts have a higher mediacount than colorcount?",
    "List all artifacts created between 1500 and 1600",
    "How many artifacts have no media files?",
    "What are all the distinct hues used in the dataset?",
    "What are the top 5 most used colors by frequency?",
    "What is the average coverage percentage for each hue?",
    "List all colors used for a given artifact ID",
    "What is the total number of color entries in the dataset?",
    "List artifact titles and hues for all artifacts belonging to the Byzantine culture",
    "List each artifact title with its associated hues",
    "Get artifact titles, cultures, and media ranks where the period is not null",
    "Find artifact titles ranked in the top 10 that include the color hue Grey",
    "How many artifacts exist per classification, and what is the average media count for each?",
    "Find minimum rank and name it with aliases name topper",
    "List all artifact along with thier classification name,culture,period and hue sort by classification name",
    "Select classification and valid if it has hue as green",
    "Select clasiification name starting with s",
    "select hue  that does not start with g and ends with n without duplication"

),
            index=None,
            placeholder="Select Query"
        )
        if st.button("EXECUTE QUERY :rocket:") and option_query: 
            result = display_query_output(option_query,st.session_state.connection,st.session_state.cursor)
            st.subheader("OUTPUT FOR QUERY")
            st.dataframe(result)
            
if __name__ == "__main__":
    main()
