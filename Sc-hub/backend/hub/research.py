"""Admin-only evidence dossiers, deliberately separate from qualification and execution."""
from ipaddress import ip_address
from urllib.parse import urlsplit
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import serializers as s
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Research, Site
from .services import Conflict, lock

USAGES = ("Consultation", "Collecte automatisée", "Stockage des métadonnées", "Extraits",
          "Résumé automatisé", "Analyse IA", "Veille interne", "Publication Africa-Chain",
          "Attribution", "Redistribution")
FIELDS = ("Titre", "URL canonique", "Source", "Publication", "Modification", "Langue",
          "Catégorie", "Auteur", "Résumé", "Extrait", "Pays", "Organisations", "Secteur", "Indicateurs")
DECISIONS = ("À confirmer", "Autorisé", "Restreint", "Interdit")
CHANNELS = ("RSS", "Atom", "API", "HTML", "Fichiers")
STATES = ("Documenté", "Identifié", "Accès restreint", "Non trouvé", "À confirmer")


class Strict(s.Serializer):
    def to_internal_value(self, data):
        if not isinstance(data, dict) or set(data) - set(self.fields):
            raise s.ValidationError({"detail": "Structure documentaire invalide."})
        return super().to_internal_value(data)


class PublicLink(s.URLField):
    def to_internal_value(self, data):
        value = super().to_internal_value(data)
        try:
            parts = urlsplit(value)
            host = (parts.hostname or "").lower()
            if (parts.scheme != "https" or parts.username is not None or parts.port not in (None,443)
                    or parts.query or "\\" in value or "." not in host
                    or host.endswith((".local",".internal",".localhost",".lan",".home",".arpa","."))
                    or not host.split(".")[-1].isalpha()):
                raise ValueError
            try:
                ip_address(host)
            except ValueError:
                return value
        except ValueError:
            pass
        raise s.ValidationError("Lien HTTPS public requis sans paramètres ni identifiants.")


class Topic(Strict):
    label = s.CharField(max_length=140)
    family = s.ChoiceField(choices=["Actualités","Communiqués","Rapports","Données"])
    url = PublicLink(max_length=700)
    languages = s.ListField(child=s.ChoiceField(choices=["FR","AR","EN"]),max_length=3)
    frequency = s.CharField(max_length=180)
    access = s.CharField(max_length=220)


class Channel(Strict):
    kind = s.ChoiceField(choices=CHANNELS)
    status = s.ChoiceField(choices=STATES)
    url = PublicLink(max_length=700,allow_blank=True)
    detail = s.CharField(max_length=450)

    def validate(self, data):
        if data["status"] in STATES[:3] and not data["url"]:
            raise s.ValidationError("Référence requise pour ce canal.")
        return data


class Evidence(Strict):
    label = s.CharField(max_length=120)
    url = PublicLink(max_length=700)
    note = s.CharField(max_length=600)


class Dossier(Strict):
    checked = s.DateField()
    publisher = s.CharField(max_length=180)
    category = s.CharField(max_length=120)
    zone = s.CharField(max_length=100)
    priority = s.ChoiceField(choices=["P1","P2","P3"])
    relevance = s.ChoiceField(choices=["Haute","Moyenne","Faible"])
    focus = s.CharField(max_length=600)
    topics = Topic(many=True,allow_empty=False,max_length=30)
    channels = Channel(many=True,max_length=30)
    rights = s.DictField(child=s.ChoiceField(choices=DECISIONS))
    permissions = s.DictField(child=s.ChoiceField(choices=DECISIONS))
    rationale = s.CharField(max_length=1000)
    limits = s.CharField(max_length=500)
    proposal = s.CharField(max_length=300)
    question = s.CharField(max_length=700)
    refs = Evidence(many=True,allow_empty=False,max_length=30)
    compatibility = s.ChoiceField(choices=["Non testée","À qualifier","Validée","Incompatible"])

    def validate(self, data):
        if set(data["rights"]) != set(USAGES) or set(data["permissions"]) != set(FIELDS):
            raise s.ValidationError("Matrice incomplète.")
        if {x["kind"] for x in data["channels"]} != set(CHANNELS):
            raise s.ValidationError("Les cinq canaux sont requis.")
        data["checked"] = data["checked"].isoformat()
        return data


class Summary(s.Serializer):
    priority = s.CharField()
    languages = s.ListField(child=s.CharField())
    channels = s.ListField(child=s.CharField())
    internal = s.CharField()
    public = s.CharField()
    compatibility = s.CharField()
    review = s.CharField()
    pending = s.BooleanField()
    documented = s.BooleanField()


def summary(site):
    obj = getattr(site,"research",None)
    if not obj or obj.source_url != site.url:
        return None
    d = obj.document
    return dict(priority=d["priority"], review=obj.review,
                languages=sorted({lang for t in d["topics"] for lang in t["languages"]}),
                channels=sorted({c["kind"] for c in d["channels"] if c["status"] in STATES[:3]}),
                internal=d["rights"]["Veille interne"], public=d["rights"]["Publication Africa-Chain"],
                pending="À confirmer" in [*d["rights"].values(), *d["permissions"].values()],
                documented=any(c["status"]=="Documenté" for c in d["channels"]),
                compatibility=d["compatibility"])


def response(data):
    return Response(data,headers={"Cache-Control":"private, no-store"})


class Record(s.Serializer):
    revision = s.IntegerField()
    document = Dossier()
    edited = s.ListField(child=s.CharField())
    review = s.CharField()
    reviewed = s.DateTimeField(allow_null=True)
    comment = s.CharField(allow_blank=True)


class Correction(Strict):
    revision = s.IntegerField(min_value=1)
    changes = s.DictField(allow_empty=False)


class Decision(Strict):
    revision = s.IntegerField(min_value=1)
    review = s.ChoiceField(choices=["reviewed","revise","pending"])
    comment = s.CharField(max_length=1000,allow_blank=True)


def find(pk):
    obj = get_object_or_404(Research.objects.select_related("site"),site_id=pk)
    if obj.source_url != obj.site.url:
        raise Conflict("URL modifiée. Un nouveau dossier est nécessaire.")
    return obj


def revise(pk, data, review=False):
    lock()
    obj = find(pk)
    form = (Decision if review else Correction)(data=data)
    form.is_valid(raise_exception=True)
    values = form.validated_data
    if values["revision"] != obj.revision:
        raise Conflict("Dossier modifié. Fermez et rechargez le catalogue.")
    if review:
        obj.review = values["review"]
        obj.comment = values["comment"]
        obj.reviewed = timezone.now() if obj.review != "pending" else None
    else:
        form = Dossier(data={**obj.document,**values["changes"]})
        form.is_valid(raise_exception=True)
        obj.document = dict(form.validated_data)
        obj.edited = sorted(set(obj.edited).union(values["changes"]))
        obj.review, obj.reviewed = "pending", None
    obj.revision += 1
    obj.save()
    return response(Record(obj).data)


class Detail(APIView):
    @extend_schema(responses=Record)
    def get(self,request,pk):
        return response(Record(find(pk)).data)

    @extend_schema(request=Correction,responses=Record)
    @transaction.atomic
    def patch(self,request,pk):
        return revise(pk,request.data)


class Review(APIView):
    @extend_schema(request=Decision,responses=Record)
    @transaction.atomic
    def post(self,request,pk):
        return revise(pk,request.data,True)


class Overview(APIView):
    @extend_schema(responses=dict)
    def get(self,request):
        entries=[summary(site) for site in Site.objects.filter(archived=False).select_related("research")]
        docs=[x for x in entries if x]
        return response(dict(total=len(entries), examined=len(docs),
            documented=sum(x["documented"] for x in docs),
            reviewed=sum(x["review"]=="reviewed" for x in docs),
            pending=sum(x["pending"] for x in docs),
            feeds=sum(bool({"RSS","Atom","API"} & set(x["channels"])) for x in docs),
            incompatible=sum(x["compatibility"]=="Incompatible" for x in docs)))
