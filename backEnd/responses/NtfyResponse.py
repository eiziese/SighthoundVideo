#*****************************************************************************
#
# NtfyResponse.py
#    Response: send a phone alert through an ntfy server
#
#*****************************************************************************
#
#
# Copyright 2013-2022 Sighthound, Inc.
#
# Licensed under the GNU GPLv3 license found at
# https://www.gnu.org/licenses/gpl-3.0.txt
#
# Alternative licensing available from Sighthound, Inc.
# by emailing opensource@sighthound.com
#
# This file is part of the Sighthound Video project which can be found at
# https://github.com/sighthoundinc/SighthoundVideo
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; using version 3 of the License.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, write to the Free Software
# Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA  02111, USA.
#
#
#*****************************************************************************

"""
## @file
Phone alerts via ntfy (https://ntfy.sh): an HTTP POST of a short text message
to <server>/<topic>.  Anyone subscribed to the topic in the ntfy phone app
gets a notification.  This replaces the Sighthound mobile push and IFTTT
actions, whose cloud services have been shut down.

Delivery reuses the response runner's webhook action, so alerts get the same
per-object de-duplication and logging as webhooks.
"""

import urllib.parse

from appCommon.CommonStrings import kDefaultNtfyServer
from .WebhookResponse import WebhookResponse


##############################################################################
def makeNtfyUrl(server, topic, title="Sighthound Video"):
    """Build the URL to POST an ntfy message to.

    ntfy takes the notification title and tags as query parameters, which
    lets us send them through the plain webhook action.

    @param  server  The ntfy server, e.g. https://ntfy.sh.  Empty for default.
    @param  topic   The topic name.
    @param  title   The notification title.
    @return url     The URL.
    """
    server = (server or kDefaultNtfyServer).strip().rstrip('/')
    if '://' not in server:
        server = 'https://' + server
    query = urllib.parse.urlencode({'title': title, 'tags': 'rotating_light'})
    return "%s/%s?%s" % (server, urllib.parse.quote(topic.strip(), safe=''),
                         query)


##############################################################################
def validateNtfyTopic(topic):
    """Check an ntfy topic name.

    @param  topic  The topic.
    @return error  An error string, or None if the topic is OK.
    """
    topic = (topic or '').strip()
    if not topic:
        return "Please enter an ntfy topic name."
    if len(topic) > 64 or not all(c.isalnum() or c in '-_' for c in topic):
        return ("ntfy topic names can only use letters, numbers, '-' and '_' "
                "(up to 64 characters).")
    return None


##############################################################################
class NtfyResponse(WebhookResponse):
    """Send a phone alert through ntfy when the rule triggers."""

    ###########################################################
    def __init__(self, ruleName, camLoc, responseRunnerQueue, configDict={}):
        """NtfyResponse constructor.

        @param  ruleName             The name of the rule containing this
                                     response.
        @param  camLoc               The camera location.
        @param  responseRunnerQueue  A queue that the response runner proc is
                                     listening to.
        @param  configDict           User configuration: 'ntfyServer' and
                                     'ntfyTopic'.
        """
        webhookConfig = {
            'webhookUri': makeNtfyUrl(configDict.get('ntfyServer', ''),
                                      configDict.get('ntfyTopic', ''),
                                      "%s: %s" % (camLoc, ruleName)),
            'webhookContentType': 'text/plain',
            # WebhookResponse fills in {SvEventTime} for each event.
            'webhookContent': 'Rule "%s" triggered on camera "%s" at '
                              '{SvEventTime}.' % (ruleName, camLoc),
        }
        super(NtfyResponse, self).__init__(ruleName, camLoc,
                                           responseRunnerQueue, webhookConfig)
