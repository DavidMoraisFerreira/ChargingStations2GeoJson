import json
import unittest
import xml.etree.ElementTree as ET
from unittest.mock import patch

import ChargingStations2GeoJson as converter


class TestAccess(unittest.TestCase):
    def properties(self, *names):
        station = ET.fromstring("""
            <Placemark xmlns="http://www.opengis.net/kml/2.2">
                <name>Chargy Test</name>
                <visibility>1</visibility>
                <ExtendedData>
                    <Data name="CPnum"><value>%d</value></Data>
                </ExtendedData>
                <Point><coordinates>6,49</coordinates></Point>
            </Placemark>
        """ % len(names))
        namespace = "http://www.opengis.net/kml/2.2"
        extended = station.find("{%s}ExtendedData" % namespace)
        for index, name in enumerate(names):
            data = ET.SubElement(extended, "{%s}Data" % namespace, name="chargingdevice")
            ET.SubElement(data, "{%s}value" % namespace).text = json.dumps({
                "id": index, "name": name, "numberOfConnectors": 1,
                "connectors": [{"description": "AVAILABLE", "maxchspeed": 22}]
            })
        with patch.dict(converter.ns, ns=namespace):
            return converter.process_charging_station(station)["properties"]

    def test_restricted(self):
        properties = self.properties("CP1 (accès restreint)")
        self.assertEqual(properties["access"], "private")

    def test_multiple_restricted(self):
        properties = self.properties("CP1 (ACCÈS RESTREINT)", "CP2 (accès restreint)")
        self.assertEqual(properties["access"], "private")
        self.assertEqual(properties["capacity"], 2)

    def test_unmarked(self):
        self.assertNotIn("access", self.properties("CP1"))

    def test_mixed(self):
        for names in [("CP1", "CP2 (accès restreint)"), ("CP1 (accès restreint)", "CP2")]:
            self.assertNotIn("access", self.properties(*names))
