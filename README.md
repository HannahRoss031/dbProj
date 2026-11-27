## Database Design Project | Fall 2026

## Hannah Ross 

### Files: 

**__init__.py**: handles the database configuaraion and the connection to the database. 
- Includes the `login_manager` so that its created and attached to the app
before other routes/models are loaded 
    - routes need `login_manager` to be ready, and initialization before can 
also help with avoiding circular imports 

**models.py**: defines the structure of project database tables using python classes
1. User Table

| Field    | Type         | Null | Key | Default | Extra          |
|----------|--------------|------|-----|---------|----------------|
| userId   | int(11)      | NO   | PRI | NULL    | auto_increment |
| username | varchar(80)  | NO   | UNI | NULL    |                |
| password | varchar(255) | NO   |     | NULL    |                |

- additional methods: 
    - `get_id(self)`: used in later implementation to map a user to a specific action, UI result (ex. introducing user name to the screen after login)
    - `__repr__(self)`: shows the username in representation, mostly for de-
    bugging purposes. 

2. UserHistory Table

| Field      | Type        | Null | Key | Default | Extra          |
|----------|--------------|------|-----|---------|----------------|
| userId     | int(11)     | NO   | MUL | NULL    |                |
| historyId  | int(11)     | NO   | PRI | NULL    | auto_increment |
| franchId   | varchar(20) | NO   |     | NULL    |                |
| selectTime | datetime    | NO   |     | NULL    |                |

- additional methods:
    - `__repr__(self)`: shows the username in representation, mostly for de-
    bugging purposes. 

**queries.py**: script that holds all methods used to compute results for each html page
- list of methods: 
`get_all_franchises`, `update_user_hist_table`, `pick_random_person`, `num_seasons_and_games`, `list_positions`, `total_num_seasons`, `list_accomplishments`, `hall_of_fame`, `build_player_report`, `manager_seasons_and_games`, `total_manager_seasons`, `post_season_series`, `manager_report`, `cheat_players`, `list_players`, `managers`, `franchise_history`
- (details of each method are commented above its implementation)

**routes.py**: handles the API movement within the aoo
- Defines endpoints
- Maps URLs to functions
- Processes data and returns responses 
- (details of each method are commented above its implementation)

**config.py**: the file where database/app setup configurations are made
- Holds app settings and environment variables 
- Implements the dictionary of values for the database set by `csi3335f2026.py`

**requirements.txt**: holds the allowed libraries for the project 


### Running the App:

1. Ensure the 'baseball' database is running on your own machine. 
2. Create a virtual env > `python -m venv venv`
3. Activate virtual env > `venv\Scripts\activate 
4. Install required libraries > `pip install -r requirements.txt`
5. (Install flask if needed > `pip install flask`)
6. Run flask app > `python -m flask run`