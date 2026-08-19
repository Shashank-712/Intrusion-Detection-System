import json

from channels.generic.websocket import AsyncWebsocketConsumer


class AlertConsumer(AsyncWebsocketConsumer):

    async def connect(self):

        await self.channel_layer.group_add(
            'alerts_group',
            self.channel_name
        )

        await self.accept()


    async def disconnect(self, close_code):

        await self.channel_layer.group_discard(
            'alerts_group',
            self.channel_name
        )


    async def send_alert(self, event):

        await self.send(text_data=json.dumps({

            'source_ip': event['source_ip'],
            'attack_type': event['attack_type'],
            'severity': event['severity'],
        }))