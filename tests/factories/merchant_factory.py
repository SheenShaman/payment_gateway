import factory

from app.models import Merchant


class MerchantFactory(factory.Factory):
    class Meta:
        model = Merchant

    name = factory.Faker("name")
    api_token = factory.Faker("uuid4")
    api_secret = "supersecret"
