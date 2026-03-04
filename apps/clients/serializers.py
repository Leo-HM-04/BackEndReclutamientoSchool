"""
Serializers para la app de Clients
"""
from rest_framework import serializers
from .models import Client, ContactPerson, ClientContract


class ContactPersonSerializer(serializers.ModelSerializer):
    """Serializer para ContactPerson"""
    
    class Meta:
        model = ContactPerson
        fields = '__all__'
        read_only_fields = ['id', 'created_at']


class ClientSerializer(serializers.ModelSerializer):
    """Serializer para Client"""
    
    contacts = ContactPersonSerializer(many=True, read_only=True)
    assigned_to_name = serializers.CharField(
        source='assigned_to.get_full_name', 
        read_only=True
    )
    created_by_name = serializers.CharField(
        source='created_by.get_full_name', 
        read_only=True
    )
    full_address = serializers.CharField(read_only=True)
    active_profiles_count = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Client
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by']


class ClientCreateSerializer(serializers.ModelSerializer):
    """Serializer para crear clientes"""
    
    contacts = ContactPersonSerializer(many=True, required=False)
    
    class Meta:
        model = Client
        exclude = ['created_by', 'created_at', 'updated_at']
    
    def create(self, validated_data):
        contacts_data = validated_data.pop('contacts', [])
        client = Client.objects.create(**validated_data)
        
        for contact_data in contacts_data:
            ContactPerson.objects.create(client=client, **contact_data)
        
        return client


class ClientContractSerializer(serializers.ModelSerializer):
    """Serializer para contratos de clientes"""
    client_name = serializers.CharField(source='client.company_name', read_only=True)
    uploaded_by_name = serializers.SerializerMethodField()
    file_url = serializers.SerializerMethodField()

    class Meta:
        model = ClientContract
        fields = '__all__'
        read_only_fields = ['id', 'original_filename', 'uploaded_by', 'created_at', 'updated_at']

    def get_uploaded_by_name(self, obj):
        if obj.uploaded_by:
            return obj.uploaded_by.get_full_name() or obj.uploaded_by.username
        return None

    def get_file_url(self, obj):
        request = self.context.get('request')
        if obj.file and request:
            url = request.build_absolute_uri(obj.file.url)
            # Forzar HTTPS si el request original fue HTTPS (detrás de proxy)
            if request.is_secure() or request.META.get('HTTP_X_FORWARDED_PROTO') == 'https':
                url = url.replace('http://', 'https://', 1)
            return url
        elif obj.file:
            return obj.file.url
        return None