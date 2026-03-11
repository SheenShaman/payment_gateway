import factory

from app.models import Merchant


class MerchantFactory(factory.Factory):
    class Meta:
        model = Merchant

    id = factory.Sequence(lambda n: n + 1)
    name = factory.Faker("name")
    api_token = factory.Faker("uuid4")
    api_secret = "secret"
