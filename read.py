import polars as pl
from pathlib import Path

class Reader:
    def __init__(self, folder_path):
        self.folder_path = Path(folder_path)

    def read_all_csv(self):
        dataframes = {}

        for file_path in self.folder_path.glob('*.csv'):
            dataframes[file_path.name] = pl.read_csv(file_path)

        return dataframes
