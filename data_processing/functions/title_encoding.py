def extract_type(title):
    """
    3 Bedroom Apartment -> Apartment
    Other -> Other
    2 Bathroom Villa -> Villa
    12 Bedroom Detached Villa -> Detached Villa
    Guest House -> Guest House
    """

    parts = title.split()
    if len(parts) >= 2 and parts[0].isdigit():
        return " ".join(parts[1:])
    else:
        return title
    
def add_types_to_df(df, title_col="title"):
    df["type"] = df[title_col].apply(extract_type)
    return df

def encode_types_by_price(df):
    """
    Encode property types by their mean price.
    """
    type_mean_price = df.groupby("type")["price"].mean().to_dict()
    global_avg = df["price"].mean()
    
    df[f"type_encoded"] = df["type"].apply(lambda t: type_mean_price.get(t, global_avg))
    return df, type_mean_price, global_avg