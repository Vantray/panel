import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from app.config import settings
from app.db import GetDB, crud
from app.db.models import Admin, User
from app.models.admin import AdminCreate, AdminPartialModify
from app.utils.system import readable_size
from cli import utils

app = typer.Typer(no_args_is_help=True)


def validate_telegram_id(value: int | str) -> int:
    if not value:
        return 0
    if not isinstance(value, int) and not value.isdigit():
        raise typer.BadParameter("Telegram ID must be an integer.")
    if int(value) < 0:
        raise typer.BadParameter("Telegram ID must be a positive integer.")
    return int(value)


def validate_discord_webhook(value: str) -> str:
    if not value or value == "0":
        return ""
    if not value.startswith("https://discord.com/api/webhooks/"):
        utils.error("Discord webhook must start with 'https://discord.com/api/webhooks/'")
    return value


def calculate_admin_usage(admin_id: int) -> str:
    with GetDB() as db:
        row = db.query(func.sum(User.used_traffic)).filter_by(admin_id=admin_id).first()
        assert row  # aggregate query always returns a single row
        return readable_size(int(row[0] or 0))


def calculate_admin_reseted_usage(admin_id: int) -> str:
    with GetDB() as db:
        usage = db.query(func.sum(User.reseted_usage)).filter_by(admin_id=admin_id).scalar()
        return readable_size(int(usage or 0))


@app.command(name="list")
def list_admins(
    offset: int | None = typer.Option(None, *utils.FLAGS["offset"]),
    limit: int | None = typer.Option(None, *utils.FLAGS["limit"]),
    username: str | None = typer.Option(None, *utils.FLAGS["username"], help="Search by username"),
) -> None:
    """Displays a table of admins"""
    with GetDB() as db:
        admins: list[Admin] = crud.get_admins(db, offset=offset, limit=limit, username=username)
        utils.print_table(
            table=Table(
                "Username",
                "Usage",
                "Reseted usage",
                "Users Usage",
                "Is sudo",
                "Created at",
                "Telegram ID",
                "Discord Webhook",
            ),
            rows=[
                (
                    str(admin.username),
                    calculate_admin_usage(admin.id),
                    calculate_admin_reseted_usage(admin.id),
                    readable_size(admin.users_usage),
                    "✔️" if admin.is_sudo else "✖️",
                    utils.readable_datetime(admin.created_at),
                    str(admin.telegram_id or "✖️"),
                    str(admin.discord_webhook or "✖️"),
                )
                for admin in admins
            ],
        )


@app.command(name="delete")
def delete_admin(
    username: str = typer.Option(..., *utils.FLAGS["username"], prompt=True),
    yes_to_all: bool = typer.Option(False, *utils.FLAGS["yes_to_all"], help="Skips confirmations"),
) -> None:
    """
    Deletes the specified admin

    Confirmations can be skipped using `--yes/-y` option.
    """
    with GetDB() as db:
        admin = crud.get_admin(db, username=username)
        if not admin:
            utils.error(f'There\'s no admin with username "{username}"!')
        assert admin  # error() exits the CLI above

        if yes_to_all or typer.confirm(f'Are you sure about deleting "{username}"?', default=False):
            crud.remove_admin(db, admin)
            utils.success(f'"{username}" deleted successfully.')
        else:
            utils.error("Operation aborted!")


@app.command(name="create")
def create_admin(
    username: str = typer.Option(..., *utils.FLAGS["username"], show_default=False, prompt=True),
    is_sudo: bool = typer.Option(False, *utils.FLAGS["is_sudo"], prompt=True),
    password: str = typer.Option(
        ..., prompt=True, confirmation_prompt=True, hide_input=True, hidden=True, envvar=utils.PASSWORD_ENVIRON_NAME
    ),
    telegram_id: int = typer.Option(
        0, *utils.FLAGS["telegram_id"], prompt="Telegram ID", show_default=False, callback=validate_telegram_id
    ),
    discord_webhook: str = typer.Option(
        "", *utils.FLAGS["discord_webhook"], prompt=True, show_default=False, callback=validate_discord_webhook
    ),
) -> None:
    """
    Creates an admin

    Password can also be set using the `VANTRAY_ADMIN_PASSWORD` environment variable for non-interactive usages.
    """
    with GetDB() as db:
        try:
            crud.create_admin(
                db,
                AdminCreate(
                    username=username,
                    password=password,
                    is_sudo=is_sudo,
                    telegram_id=telegram_id,
                    discord_webhook=discord_webhook,
                ),
            )
            utils.success(f'Admin "{username}" created successfully.')
        except IntegrityError:
            utils.error(f'Admin "{username}" already exists!')


@app.command(name="update")
def update_admin(username: str = typer.Option(..., *utils.FLAGS["username"], prompt=True, show_default=False)) -> None:
    """
    Updates the specified admin

    NOTE: This command CAN NOT be used non-interactively.
    """

    def _get_modify_model(admin: Admin) -> AdminPartialModify:
        Console().print(Panel(f'Editing "{username}". Just press "Enter" to leave each field unchanged.'))

        is_sudo: bool = typer.confirm("Is sudo", default=admin.is_sudo)
        new_password: str | None = (
            typer.prompt("New password", default="", show_default=False, confirmation_prompt=True, hide_input=True)
            or None
        )

        telegram_id: str = typer.prompt("Telegram ID (Enter 0 to clear current value)", default=admin.telegram_id or "")
        validated_telegram_id = validate_telegram_id(telegram_id)

        discord_webhook: str = typer.prompt(
            "Discord webhook (Enter 0 to clear current value)", default=admin.discord_webhook or ""
        )
        validated_discord_webhook = validate_discord_webhook(discord_webhook)

        return AdminPartialModify(
            is_sudo=is_sudo,
            password=new_password,
            telegram_id=validated_telegram_id,
            discord_webhook=validated_discord_webhook,
        )

    with GetDB() as db:
        admin = crud.get_admin(db, username=username)
        if not admin:
            utils.error(f'There\'s no admin with username "{username}"!')
        assert admin  # error() exits the CLI above

        crud.partial_update_admin(db, admin, _get_modify_model(admin))
        utils.success(f'Admin "{username}" updated successfully.')


@app.command(name="import-from-env")
def import_from_env(
    yes_to_all: bool = typer.Option(False, *utils.FLAGS["yes_to_all"], help="Skips confirmations"),
) -> None:
    """
    Imports the sudo admin from env

    Confirmations can be skipped using `--yes/-y` option.

    What does it do?
      - Creates a sudo admin according to `SUDO_USERNAME` and `SUDO_PASSWORD`.
      - Links any user which doesn't have an `admin_id` to the imported sudo admin.
    """
    username, password = settings.sudo_username, settings.sudo_password.get_secret_value()
    if not (username and password):
        utils.error(
            "Unable to get SUDO_USERNAME and/or SUDO_PASSWORD.\n"
            "Make sure you have set them in the env file or as environment variables."
        )

    with GetDB() as db:
        admin: Admin | None = None

        # If env admin already exists
        if current_admin := crud.get_admin(db, username=username):
            if not yes_to_all and not typer.confirm(
                f'Admin "{username}" already exists. Do you want to sync it with env?', default=None
            ):
                utils.error("Aborted.")

            admin = crud.partial_update_admin(db, current_admin, AdminPartialModify(password=password, is_sudo=True))
        # If env admin does not exist yet
        else:
            admin = crud.create_admin(db, AdminCreate(username=username, password=password, is_sudo=True))

        updated_user_count = db.query(User).filter_by(admin_id=None).update({"admin_id": admin.id})
        db.commit()

        utils.success(
            f'Admin "{username}" imported successfully.\n'
            f"{updated_user_count} users' admin_id set to the {username}'s id.\n"
            "You must delete SUDO_USERNAME and SUDO_PASSWORD from your env file now."
        )
