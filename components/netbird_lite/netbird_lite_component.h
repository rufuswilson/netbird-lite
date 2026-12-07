#pragma once

#include <string>
#include "esphome/core/component.h"

namespace esphome::netbird_lite {

class NetBirdLite : public Component {
 public:
  void set_management_url(const std::string &url) { this->management_url_ = url; }
  void set_setup_key(const std::string &key) { this->setup_key_ = key; }
  void set_hostname(const std::string &hostname) { this->hostname_ = hostname; }
  void loop() override;
  void dump_config() override;

 protected:
  std::string management_url_;
  std::string setup_key_;
  std::string hostname_;
  bool start_attempted_{false};
};

}  // namespace esphome::netbird_lite
