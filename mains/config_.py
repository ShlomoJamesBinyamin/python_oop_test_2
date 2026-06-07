from log_files.logger import log, line, failure
import configparser
import io


def config_():
    return configparser.ConfigParser()


def new_config(user):
    """Save logged-in user to preferences.ini."""
    config["user_information"] = {
        'saved_id'        : f'{user.id}'         if user.id         else '',
        'saved_first_name': f'{user.first_name}' if user.first_name else '',
        'saved_last_name' : f'{user.last_name}'  if user.last_name  else '',
    }
    print(f"\n{line}| New Saved User {user.fullname}")
    with io.open('preferences.ini', 'w', encoding='utf-8') as configfile:
        config.write(configfile)
    log.info("SET NEW USER PREFERENCES")


def get_saved_user_info():
    """pre_logged in user"""
    try:
        config.read('preferences.ini')
        has_id     = config['user_information'].get('saved_id', '').strip()
        first_name = config['user_information'].get('saved_first_name', '').strip()
        last_name  = config['user_information'].get('saved_last_name', '').strip()
        if not has_id:
            return None
        from db_files import db_actions
        return db_actions.search_customer(first_name, last_name, int(has_id))
    except Exception as e:
        print(f"{failure}: Failed To Load Saved Data: {e}")
        log.error("FAILED EXTRACTING DATA FROM preferences.ini")
        return None


config = config_()
