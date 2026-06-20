def request_response_classificationData(classification_url,apiKey,R):
    classification_request={
        "apikey":apiKey,
        "size":100,
        "page":1

    }
    classification_response = R.get(classification_url,classification_request)
    return classification_response.json()

def filter_classification_name(classification_Data):
    classification_name=[]
    for i in classification_Data["records"]:
            if i.get('objectcount')>= 2500:
                classification_name.append(i['name'])
    return classification_name



def main():
    import requests as R
    import json
    classification_url ="https://api.harvardartmuseums.org/classification"
    apiKey ="27031d14-e160-404f-ad25-16478e7b4b95"
    
    classification_Data = request_response_classificationData(classification_url,apiKey,R)
    filter_classification_name_fun = filter_classification_name(classification_Data)
    print(filter_classification_name_fun)
    print(classification_Data["records"])
    #with open("harvard_objects.json", "w", encoding="utf-8") as f:
     #   json.dump(object_Data, f, ensure_ascii=False, indent=2)

main()