import argparse
import sys
import auth
import asyncio
from cli import args, auth_cli, claimer, menu
import core
import updater

VERSION = "2.0.0"


async def main(parsed_args: argparse.Namespace) -> int:
    menu.set_and_display_title(VERSION)

    ctx = core.Context(parsed_args)

    if parsed_args.disable_ssl:
        ctx.log.message(
            ctx.ast.get_ui_str("main.ssl_disabled_warning"),
            hide_date_time=True,
            exclude_from_webhooks=True,
        )

    webhook_task = asyncio.create_task(ctx.log.webhook_loop())

    try:
        if ctx.cfg.global_config["check_for_updates"]:
            latest_version = await updater.check_for_updates(
                VERSION, not parsed_args.disable_ssl
            )
            if latest_version:
                ctx.log.message(
                    ctx.ast.get_ui_str("main.update_available").format(latest_version),
                    hide_date_time=True,
                    exclude_from_webhooks=True,
                )

        if not auth.read_auth():
            if parsed_args.skip_to_claimer:
                ctx.log.message(
                    ctx.ast.get_ui_str("claimer.no_accounts"),
                    hide_date_time=True,
                    exclude_from_webhooks=True,
                )
                return 1
            await auth_cli.add_account(ctx)

        if parsed_args.skip_to_claimer:
            await claimer.loop(ctx)
        else:
            await menu.main_menu(ctx)
    except (KeyboardInterrupt, asyncio.CancelledError):
        ctx.log.message(
            ctx.ast.get_ui_str("menu.quitting"),
            exclude_from_webhooks=True,
            hide_date_time=True,
        )
    finally:
        await ctx.epic.session.aclose()
        if not webhook_task.done():
            await ctx.log.webhook_queue.join()
        webhook_task.cancel()
        try:
            await webhook_task
        except asyncio.CancelledError:
            pass
        await ctx.log.webhook_session.aclose()

    return 0


if __name__ == "__main__":
    parsed_args = args.parse_args(version=VERSION)
    try:
        exit_code = asyncio.run(main(parsed_args))
    except KeyboardInterrupt:
        exit_code = 0
    sys.exit(exit_code)
