from rest_framework import serializers
from .models import Friendship, Message
from users.serializers import UserPublicSerializer

class FriendshipSerializer(serializers.ModelSerializer):
    from_user = UserPublicSerializer(read_only=True)
    to_user = UserPublicSerializer(read_only=True)

    class Meta:
        model = Friendship
        fields = '__all__'
        read_only_fields = ('from_user', 'created_at', 'updated_at')

class MessageSerializer(serializers.ModelSerializer):
    from_user = UserPublicSerializer(read_only=True)
    to_user = UserPublicSerializer(read_only=True)

    class Meta:
        model = Message
        fields = '__all__'
        read_only_fields = ('from_user', 'timestamp')