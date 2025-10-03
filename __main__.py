import pulumi
import pulumi_azure_native as azure

# Configuration
config = pulumi.Config()
location = config.get("location") or "francecentral"

# 1. Créer un Resource Group
resource_group = azure.resources.ResourceGroup(
    "rg-pulumi-tp1",
    location=location,
    resource_group_name="rg-pulumi-tp1"
)

# 2. Créer un Storage Account pour les fichiers statiques
storage_account = azure.storage.StorageAccount(
    "stpulumi",
    resource_group_name=resource_group.name,
    location=resource_group.location,
    sku=azure.storage.SkuArgs(
        name=azure.storage.SkuName.STANDARD_LRS,
    ),
    kind=azure.storage.Kind.STORAGE_V2,
    account_name="stpulumitp1",  
    allow_blob_public_access=True
)

# 3. Créer un Blob Container pour héberger des fichiers statiques
blob_container = azure.storage.BlobContainer(
    "static-files",
    resource_group_name=resource_group.name,
    account_name=storage_account.name,
    container_name="static-files",
    public_access=azure.storage.PublicAccess.BLOB
)

# 4. Créer un fichier HTML de test dans le container
index_html = """
<!DOCTYPE html>
<html>
<head>
    <title>Pulumi TP1</title>
    <style>
        body { font-family: Arial; text-align: center; padding: 50px; }
        h1 { color: #5B4FE9; }
    </style>
</head>
<body>
    <h1>Bienvenue sur votre Infrastructure Pulumi ! 🚀</h1>
    <p>Ce fichier est hébergé sur Azure Blob Storage</p>
</body>
</html>
"""

blob = azure.storage.Blob(
    "index.html",
    resource_group_name=resource_group.name,
    account_name=storage_account.name,
    container_name=blob_container.name,
    blob_name="index.html",
    source=pulumi.StringAsset(index_html),
    content_type="text/html"
)

# 5. Créer un App Service Plan (pour héberger l'application web)
app_service_plan = azure.web.AppServicePlan(
    "asp-pulumi-tp1",
    resource_group_name=resource_group.name,
    location=resource_group.location,
    sku=azure.web.SkuDescriptionArgs(
        name="F1",  # Free tier
        tier="Free",
    ),
    kind="Linux",
    reserved=True  # Nécessaire pour Linux
)

# 6. Créer une Web App avec un conteneur Nginx
web_app = azure.web.WebApp(
    "webapp-pulumi-tp1",
    resource_group_name=resource_group.name,
    location=resource_group.location,
    server_farm_id=app_service_plan.id,
    site_config=azure.web.SiteConfigArgs(
        app_settings=[
            azure.web.NameValuePairArgs(
                name="WEBSITES_ENABLE_APP_SERVICE_STORAGE",
                value="false"
            ),
        ],
        always_on=False,  # False pour le tier gratuit
        linux_fx_version="DOCKER|nginx:alpine",  # Image Docker Nginx
    ),
    https_only=True
)

# Exports - URLs des ressources créées
pulumi.export("resource_group_name", resource_group.name)
pulumi.export("storage_account_name", storage_account.name)
pulumi.export("blob_container_url", pulumi.Output.concat(
    "https://",
    storage_account.name,
    ".blob.core.windows.net/",
    blob_container.name
))
pulumi.export("static_file_url", pulumi.Output.concat(
    "https://",
    storage_account.name,
    ".blob.core.windows.net/",
    blob_container.name,
    "/index.html"
))
pulumi.export("web_app_url", pulumi.Output.concat("https://", web_app.default_host_name))
pulumi.export("web_app_name", web_app.name)