
from dagster import ConfigurableResource
from sqlalchemy import Engine

from db import get_engine


class PostgresResource(ConfigurableResource):

    def get_connection(self) -> Engine:
        return get_engine()
