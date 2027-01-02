// SPDX-License-Identifier: Apache-2.0
//
// Licensed to the Apache Software Foundation (ASF) under one or more
// contributor license agreements. See the NOTICE file distributed with
// this work for additional information regarding copyright ownership.
// The ASF licenses this file to You under the Apache License, Version 2.0
// (the "License"); you may not use this file except in compliance with
// the License. You may obtain a copy of the License at
//
//    http://www.apache.org/licenses/LICENSE-2.0
//
// Unless required by applicable law or agreed to in writing, software
// distributed under the License is distributed on an "AS IS" BASIS,
// WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
// See the License for the specific language governing permissions and
// limitations under the License.

package org.solrorbit.geoip;

import com.maxmind.geoip2.DatabaseReader;
import com.maxmind.geoip2.model.CityResponse;
import java.io.File;
import java.io.IOException;
import java.net.InetAddress;
import java.util.Optional;
import org.apache.solr.common.SolrException;
import org.apache.solr.common.SolrInputDocument;
import org.apache.solr.common.util.NamedList;
import org.apache.solr.request.SolrQueryRequest;
import org.apache.solr.response.SolrQueryResponse;
import org.apache.solr.update.AddUpdateCommand;
import org.apache.solr.update.processor.UpdateRequestProcessor;
import org.apache.solr.update.processor.UpdateRequestProcessorFactory;

/**
 * Looks up the IP address in one field of each document in a MaxMind city database and writes the country name, the city name and the
 * location ("lat,lon") into three fields, as OpenSearch's geoip processor writes geoip.country_name, geoip.city_name and geoip.location.
 * A value without an entry in the database, or an entry without a property, leaves the field out. Parameters: database (path),
 * fieldName (default clientip), countryField, cityField, locationField.
 */
public class GeoIpUpdateProcessorFactory extends UpdateRequestProcessorFactory {
  private DatabaseReader reader;
  private String fieldName = "clientip";
  private String countryField = "geoip_country_name";
  private String cityField = "geoip_city_name";
  private String locationField = "geoip_location";

  @Override
  public void init(NamedList<?> args) {
    Object db = args.get("database");
    if (db == null) {
      throw new SolrException(SolrException.ErrorCode.SERVER_ERROR, "geoip: the parameter 'database' is required");
    }
    if (args.get("fieldName") != null) fieldName = args.get("fieldName").toString();
    if (args.get("countryField") != null) countryField = args.get("countryField").toString();
    if (args.get("cityField") != null) cityField = args.get("cityField").toString();
    if (args.get("locationField") != null) locationField = args.get("locationField").toString();
    try {
      reader = new DatabaseReader.Builder(new File(db.toString())).build();
    } catch (IOException e) {
      throw new SolrException(SolrException.ErrorCode.SERVER_ERROR, "geoip: cannot open " + db, e);
    }
  }

  private static final java.util.regex.Pattern IPV4 = java.util.regex.Pattern.compile("(?:[0-9]{1,3}\\.){3}[0-9]{1,3}");
  private static final java.util.regex.Pattern IPV6 = java.util.regex.Pattern.compile("[0-9A-Fa-f:.]+(?:%[A-Za-z0-9._-]+)?");

  /**
   * The address of a literal, and nothing else: a value that is not an IPv4 or IPv6 literal is refused before anything resolves it, since
   * InetAddress.getByName looks a host name up in DNS and the value comes from a document.
   */
  static InetAddress literal(String value) throws java.net.UnknownHostException {
    boolean v4 = IPV4.matcher(value).matches();
    boolean v6 = value.indexOf(':') >= 0 && IPV6.matcher(value).matches();
    if (!v4 && !v6) {
      throw new java.net.UnknownHostException("not an IP address literal: " + value);
    }
    return InetAddress.getByName(value);
  }

  @Override
  public UpdateRequestProcessor getInstance(SolrQueryRequest req, SolrQueryResponse rsp, UpdateRequestProcessor next) {
    return new UpdateRequestProcessor(next) {
      @Override
      public void processAdd(AddUpdateCommand cmd) throws IOException {
        SolrInputDocument doc = cmd.getSolrInputDocument();
        Object ip = doc.getFieldValue(fieldName);
        if (ip != null) {
          try {
            Optional<CityResponse> found = reader.tryCity(literal(ip.toString()));
            if (found.isPresent()) {
              CityResponse r = found.get();
              if (r.getCountry().getName() != null) doc.setField(countryField, r.getCountry().getName());
              if (r.getCity().getName() != null) doc.setField(cityField, r.getCity().getName());
              Double lat = r.getLocation().getLatitude();
              Double lon = r.getLocation().getLongitude();
              if (lat != null && lon != null) doc.setField(locationField, lat + "," + lon);
            }
          } catch (Exception e) {
            throw new SolrException(SolrException.ErrorCode.BAD_REQUEST, "geoip: " + ip, e);
          }
        }
        super.processAdd(cmd);
      }
    };
  }
}
