import asyncio
from datetime import datetime
import auth
import api
import core
import profiles
import utils
from cli import daily_quests_cli, llamas_cli, utils_cli, junk_cleaner_cli, item_shop_cli


async def run(ctx: core.Context) -> None:
    auth_json = auth.read_auth()
    if not auth_json:
        ctx.log.message(
            ctx.ast.get_ui_str("claimer.no_accounts"),
            exclude_from_webhooks=True,
        )
        return

    ctx.log.toggle_webhooks(True)
    try:
        ctx.log.message()

        for account_id in auth_json:
            await utils_cli.login_with_printing(ctx, auth_json, account_id)

            mcp = api.McpAPI(account_id, ctx.epic)
            manager = profiles.ProfileManager(mcp)

            await daily_quests_cli.main(ctx, manager)
            await llamas_cli.main(ctx, manager)
            await junk_cleaner_cli.main(ctx, manager)
            await item_shop_cli.main(ctx, manager)
    finally:
        ctx.log.toggle_webhooks(False)


async def sleep_until_next_run(ctx: core.Context, start_time: datetime) -> None:
    elapsed = (datetime.now() - start_time).total_seconds()
    sleep_seconds = utils.calculate_loop_sleep(ctx.args.loop, elapsed)
    display_minutes = utils.format_loop_minutes(ctx.args.loop)
    minutes_word = ctx.ast.get_plural_word("minutes", display_minutes)
    next_run_str = utils.format_next_run(sleep_seconds)

    ctx.log.message(
        ctx.ast.get_ui_str("claimer.loop.message").format(
            display_minutes, minutes_word, next_run_str
        ),
        exclude_from_webhooks=True,
    )
    await asyncio.sleep(sleep_seconds)


async def loop(ctx: core.Context) -> None:
    while True:
        start_time = datetime.now()
        await run(ctx)
        await ctx.log.webhook_queue.join()

        if ctx.args.loop <= 0:
            break

        await sleep_until_next_run(ctx, start_time)
