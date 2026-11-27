from src.read import Reader
from src.connect import Connector
from src.load import Loader

def main():
    reader = Reader("../data")
    all_dataframes = reader.read_all_csv()

    with Connector() as db:
        loader = Loader(db)
        loader.load_all_data(all_dataframes)

if __name__ == "__main__":
    main()