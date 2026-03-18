def convert_date(date: str):
    """
    Convert a date from the document's format (yyyy/MM/dd) into the wanted format (dd/MM/yyyy)
    :param date: date in format yyyy/MM/dd to convert
    """
    split_date = date.split("/")
    return f"{split_date[2]}/{split_date[1]}/{split_date[0]}"
