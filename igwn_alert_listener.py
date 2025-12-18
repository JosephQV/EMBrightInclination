import igwn_alert
import json
import time


# credential permissions:
# - read: gracedb-playground.cbc_aframe


def main(alert_client=None):
    # This is the main listener program. Many of the options are 
    # hardcoded to try out, but you should get clever with input
    # arguments, etc. 

    # Specify the server:
    SERVER = 'kafka://kafka.scimma.org/'

    # Specify an gracedb group:
    GROUP = 'gracedb-playground'

    # Define the topics to listen to. There's a check later on in the 
    # code that will get the list of topics, and then check that the topic
    # exists, and then subscribe to the topic. 
    TOPICS = ['cbc_aframe']

    # Initialize the sleekxmpp session. Here we're only specifying 
    # the username and server, but the igwn-alert documentation has the 
    # full set of inputs. 
    alert_client = igwn_alert.client(server=SERVER, group=GROUP)

    resp = on_alert()

    try:
        alert_client.listen(
            callback=resp.process_alert,
            topic=TOPICS
        )

    except (KeyboardInterrupt, SystemExit):
        # Kill the client upon exiting the loop:
        print("Disconnecting from: %s" % SERVER)
        try:
            alert_client.disconnect()
        except:
            print('disconnected')


#-------------------------------------------------
# callback class to respond to igwn-alert messages
#-------------------------------------------------
class on_alert(object):
    #--- Injest an alert ---#   
    def process_alert(self, topic=None, payload=None):
        # This is what gets called when an alert is received. The topic name 
        # that received the alert is creatively called "topic" and the payload
        # is called "payload". Note that alerts coming from GraceDB are going 
        # to be JSON-formatted. So, to do work with the data in the alert, there
        # needs to be a json.loads().
        try:
            print("%s recieved an alert from topic %s" % topic)
            self.alert_data = json.loads(payload)

	        # Do something with the alert data:
            self.gid = self.alert_data["uid"]
            print("Alert came from event ID: %s" % self.gid)
            print(self.alert_data)

        except Exception as e: print(e)


if __name__ == '__main__':
    main(alert_client=None)

