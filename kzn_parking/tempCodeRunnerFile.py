#     """
#     Creates the data folder and empty JSON files if they don't exist yet.
#     This is called once when the system starts up.
#     """
#     # Create data folder if it doesn't exist
#     from kzn_parking.storage import _write_json


# if not os.path.exists(DATA_FOLDER):
#         os.makedirs(DATA_FOLDER)

#     # Create each file with an empty list if it doesn't exist
#     for file_path in [USERS_FILE, PARKING_FILE, PAYMENTS_FILE]:
#         if not os.path.exists(file_path):
#             _write_json(file_path, [])