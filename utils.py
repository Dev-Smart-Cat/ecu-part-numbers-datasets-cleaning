import os
from pathlib import Path
from sqlalchemy import create_engine


def fill_empty_rows(df):

    """
    Fill out all empty rows with the string "Not Available".

    Parameters:
        df: Dataframe with empty rows.

    Returns:
        df: Dataframe with all rows filled out with data.
    """
    # Loop to iterate over all cols
    for col in df.columns:
        # Fill out with a string the empty rows
        df[col] = df[col].fillna("Not Available")

    return df


def import_datasets_to_db(df, df_name=str):

    '''
    Import the df cleaned to the db

    Parameters: 
        df (DataFrame): main df to import to the db.
        df_name: string to label the df into the db.

    Returns:
        Import the df to the db. 
    '''
    # Setting up the connection with the PosgreSQL
    dbname=os.getenv("DBNAME")
    user=os.getenv("USER")
    password=os.getenv("PASSWORD")
    host=os.getenv("HOST")
    port=5432

    # String connection for SQLAlchemy (using psycopg2 as driver)
    engine = create_engine(f'postgresql+psycopg2://{user}:{password}@{host}:{port}/{dbname}')

    return df.to_sql(df_name, engine, if_exists='replace', index=False)


def create_file_path(relative_file_path):

    '''
    Create a file path from the datasets on /data directory.

    Parameters: 
        str: String with the relative path from the dataset will be cleaned.

    Returns:
        Full relative from the dataset will be passed on the pd.read_csv() function.
    '''

    # Get the project's file path 
    PROJECTS_ROOT = Path("..").resolve().parent

    # Get the path from the raw .csv files locally by passing the path
    # as a env var DATA_DIR, so that GitHub Actions workflow can be directed to the 
    # synthetic .csv files on tests\fixtures on its VM
    data_dir = Path(os.getenv("DATA_DIR", "data/raw_datasets"))

    # Condition to confirm whether the data_dir is absolute or relative,
    # then a relative can be joined to the full path of the directory
    # where the .csv files are located
    if not data_dir.is_absolute():
        # Join the projects' absolute project root with the data directory
        data_dir = PROJECTS_ROOT /data_dir

    # Finally join the absolute data directory path with the passed .csv file path
    csv_path = data_dir / relative_file_path

    # Guard clause when the csv_file does not return file path 
    # or a symbolic link
    if not csv_path.is_file():
        # Raise an error when the file path is not found
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    return csv_path