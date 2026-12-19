import argparse
from api import EpicAPI, AuthAPI
from config import ConfigManager
from assets import Assets
from logger import Logger


class Context:
    def __init__(self, args: argparse.Namespace):
        self.args = args
        verify_ssl = not self.args.disable_ssl

        self.epic = EpicAPI(verify_ssl)
        self.auth = AuthAPI(self.epic)
        self.cfg = ConfigManager()

        self.log = Logger(
            self.cfg.global_config["show_date_time"],
            self.cfg.global_config["discord_webhook_url"],
            verify_ssl,
        )
        self.cfg.add_listener("show_date_time", self.log.onrep_show_date_time)
        self.cfg.add_listener("discord_webhook_url", self.log.onrep_discord_webhook_url)

        self.ast = Assets(
            self.cfg.global_config["ui_language"],
            self.cfg.global_config["items_language"],
        )
        self.cfg.add_listener("ui_language", self.ast.load_ui)
        self.cfg.add_listener("items_language", self.ast.load_items)
