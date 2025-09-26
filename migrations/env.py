from core.models import Base  # Import your SQLAlchemy Base
from database.database import SQLALCHEMY_DATABASE_URL # Import the database URL

import sys 

from alembic import context
import os  # Import the os module
from sqlalchemy import create_engine # Import create_engine
# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.

from core.models import Patient, Study, Series, Instance,User,Location, ExamCode, Event,Lexicon
config = context.config

# ... other imports ...
# from your application

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) # Add the project root to the path



# ...

def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=Base.metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()



def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    engine = create_engine(SQLALCHEMY_DATABASE_URL) # change here
    connection = engine.connect() # change here
    context.configure(
        connection=connection,  # change here
        target_metadata=Base.metadata,
    )

    try: # added try finally block
        with connection: # change here
            context.begin_transaction()
            context.run_migrations()
    finally:
        connection.close()
    

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
