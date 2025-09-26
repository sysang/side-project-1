import uuid

from django.conf import settings

from .blocks import DEFAULT_COLOR_PALETTE


SAMPLE_LOGO_IMAGE_ID = settings.SAMPLE_LOGO_IMAGE_ID
SAMPLE_BACKGROUND_IMAGE1_ID = settings.SAMPLE_BACKGROUND_IMAGE1_ID
SAMPLE_BACKGROUND_IMAGE2_ID = settings.SAMPLE_BACKGROUND_IMAGE2_ID
SAMPLE_BACKGROUND_IMAGE3_ID = settings.SAMPLE_BACKGROUND_IMAGE3_ID
SAMPLE_BACKGROUND_IMAGE4_ID = settings.SAMPLE_BACKGROUND_IMAGE4_ID
SAMPLE_MEDIUM_IMAGE1_ID = settings.SAMPLE_MEDIUM_IMAGE1_ID
SAMPLE_MEDIUM_IMAGE2_ID = settings.SAMPLE_MEDIUM_IMAGE2_ID
SAMPLE_MEDIUM_IMAGE3_ID = settings.SAMPLE_MEDIUM_IMAGE3_ID
SAMPLE_MEDIUM_IMAGE4_ID = settings.SAMPLE_MEDIUM_IMAGE4_ID
SAMPLE_CAROUSEL_PHOTO1_ID = settings.SAMPLE_CAROUSEL_PHOTO1_ID
SAMPLE_CAROUSEL_PHOTO2_ID = settings.SAMPLE_CAROUSEL_PHOTO2_ID
SAMPLE_AVATAR_PHOTO_ID = settings.SAMPLE_AVATAR_PHOTO_ID
SAMPLE_IFRAME_SOURCE = settings.SAMPLE_IFRAME_SOURCE

THEME3_COLOR_PALETTE = {
    "adhoccolor1":"#121212",
    "adhoccolor2":"#121212",
    "primarycolor":"#ff5722",
    "absoluteblack":"#000000",
    "darkbackground":"#000000",
    "graybackground":"#F3F3F3",
    "secondarycolor":"#1976d2",
    "textadhoccolor":"#555555",
    "adhocbackground":"#FFFFFF",
    "textbrightcolor":"#FFFFFF",
    "textregularcolor":"#333333",
    "regularbackground":"#FFFFFF",
    "texthighlightcolor":"#EEE117FF",
    "verylightlinecolor":"#EEEEEE",
    "highlightbackground1":"#F5F7FA",
    "highlightbackground2":"#ECF2F8",
    "highlightbackground3":"#D6E1EC"
}

def generate_header_templates():
  STREAMFIELD_HEADER_TEMPLATE = [
      {
        "type": "header_w_logo_and_nav",
        "value": {
            "logo": SAMPLE_LOGO_IMAGE_ID,
            "nav": [
                {"text": "Home", "url": "/"},
                {"text": "Blog", "url": "/blog"},
              ],
            "text_color": "inherit",
            "background_color": "#FFFFFF"
          },
        "id": uuid.uuid4()
      }
    ]

  return STREAMFIELD_HEADER_TEMPLATE


def generate_footer_w_two_cols_template():
  choices = DEFAULT_COLOR_PALETTE(is_choice=True)
  textbrightcolor_val = list(filter(lambda item: item[1] == 'textbrightcolor', choices))
  textbrightcolor_val = textbrightcolor_val[0][0] if len(textbrightcolor_val) else '' 

  STREAMFIELD_FOOTER_TEMPLATE = [
        {
          "type": "footer_w_two_cols",
          "value": {
            "primary_background_color": "#212121",
            "primary_text_color": textbrightcolor_val,
            "logo": SAMPLE_LOGO_IMAGE_ID,
            "slogan": "",
            "secondary_background_color": "#121212",
            "secondary_text_color": textbrightcolor_val,
            "left_column": [
                {
                  "type": "info_row",
                  "value": {"info": "Lorem ipsum dolor sit amet", "icon": "circle"},
                  "id": uuid.uuid4()
                }
              ],
            "right_column": [
                {
                  "type": "link_row",
                  "value": {"info": {"text": "Lorem ipsum dolor sit amet", "url": "/samplelink"}, "icon": "link"},
                  "id": uuid.uuid4()
                },
              ]
            },
          "id": uuid.uuid4()
        }
      ]

  return STREAMFIELD_FOOTER_TEMPLATE


def generate_footer_w_three_cols_templates():
    FOOTER_W_THREE_COLS = [
        {
            "type": "footer_w_three_cols",
            "value": {
                "primary_background_color": "#263238",
                "primary_text_color": "var(--textbrightcolor)",
                "left_column_heading": "Navigatie",
                "left_column": [
                    {
                        "type": "link_row",
                        "value": {
                            "info": { "text": "Contact", "url": "/test" },
                            "icon": ""
                        },
                        "id": "501b3352-55d5-498a-9720-9f7f3027f7b6"
                    },
                    {
                        "type": "link_row",
                        "value": {
                            "info": { "text": "Vacatures", "url": "/test" },
                            "icon": ""
                        },
                        "id": "507c9a07-03af-4bfd-9a90-d015ff274e0f"
                    },
                    {
                        "type": "link_row",
                        "value": {
                            "info": { "text": "Inloggen voor leden", "url": "/test" },
                            "icon": ""
                        },
                        "id": "d3960d09-9043-41f6-be68-1b9b2ca8ef68"
                    },
                    {
                        "type": "link_row",
                        "value": {
                            "info": { "text": "Algemene voorwaarden", "url": "/test" },
                            "icon": ""
                        },
                        "id": "0663ed6b-2757-4f21-a43d-4e2ff092dfc2"
                    },
                    {
                        "type": "link_row",
                        "value": {
                            "info": { "text": "Privacy policy", "url": "/test" },
                            "icon": ""
                        },
                        "id": "be00381e-b7ad-4f2d-9b9e-79f71b1543d8"
                    }
                ],
                "middle_column_heading": "Contactgegevens",
                "middle_column": [
                    {
                        "type": "info_row",
                        "value": { "info": "IMU BV", "icon": "building" },
                        "id": "90b32c11-aa99-4240-abe5-9b0560dcba5d"
                    },
                    {
                        "type": "info_row",
                        "value": { "info": "Newtonlaan 281", "icon": "house-door-fill" },
                        "id": "88095195-fec9-4988-bd22-39dccb9b0cb0"
                    },
                    {
                        "type": "info_row",
                        "value": { "info": "1111 BH Utrecht", "icon": "geo" },
                        "id": "64ba79fd-b6c7-4511-bb8f-e207327af5ac"
                    },
                    {
                        "type": "info_row",
                        "value": { "info": "info@test.com", "icon": "mailbox" },
                        "id": "e740114c-c504-44c1-83d7-e458d7871a21"
                    },
                    {
                        "type": "info_row",
                        "value": { "info": "KvK nummer: 101010", "icon": "file-ruled" },
                        "id": "282779a1-bdc8-4ad1-9c41-5e5966adab32"
                    }
                ],
                "right_column_heading": "Partners",
                "right_column": [
                    {
                        "type": "link_row",
                        "value": { "info": { "text": "Tonny Loorbach", "url": "/samplelink" }, "icon": "" },
                        "id": "f03139db-076b-4771-814e-c2667b3eab5e"
                    },
                    {
                        "type": "link_row",
                        "value": { "info": { "text": "Martijn van Tongeren", "url": "/samplelink" }, "icon": "" },
                        "id": "ed615cf3-11ca-4d3d-b932-279a83514545"
                    }
                ],
                "secondary_background_color": "#222222",
                "secondary_text_color": "var(--textbrightcolor)",
                "copyright": "\u00a9 All Rights Reserved",
                "facebook": "https://www.facebook.com/",
                "instagram": "https://www.instagram.com",
                "linkedin": "https://www.linkedin.com",
                "youtube": "https://youtube.com"
            },
            "id": "7770cbeb-c58c-494f-983d-578af948dc6b"
        }
    ]

    return FOOTER_W_THREE_COLS


def generate_body_templates():
  BACKGROUND_IMAGE_LAYER_TPL = {
        "type": "background_image_layer",
        "value": {"image": SAMPLE_BACKGROUND_IMAGE1_ID, "vertical_shifted_distance": 0},
        "id": uuid.uuid4()
      }

  INTRO_PANEL_W_LINK_BTN_TPL = {
        "type": "intro_panel_w_link_btn",
        "value": {
            "text_color": "inherit",
            "heading": "<p>Lorem ipsum dolor sit amet.</p>",
            "paragraph": "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed iaculis ultrices ligula, sed.",
            "button_link": {
                "text": "Lorem ipsum dolor sit amet.",
                "remark": "Lorem ipsum dolor sit amet.",
                "additional_remark": " Lorem ipsum dolor sit amet, consectetur adipiscing.",
                "url": "/loremipsum/",
                "action_binding": "tap:box-aabbffdd-01.open",
                "rounded_corner": "0.25rem",
                "css_class": "transform_scale_09"
              },
            "background_image": SAMPLE_BACKGROUND_IMAGE1_ID,
            "background_color": "#000000",
            "background_opacity": "0.75",
            "layout": "one_column_central_content"
          },
        "id": uuid.uuid4()
      }

  FEATURE_LIST_W_ICONS_TPL = {
        "type": "feature_list_w_icons",
        "value": {
            "features": [
                {"title": "Ut enim ad minima veniam", "icon": "star-fill"},
                {"title": "Ut enim ad minima veniam", "icon": "award"},
                {"title": "Ut enim ad minima veniam", "icon": "cash"},
                {"title": "Ut enim ad minima veniam", "icon": "calculator"}
              ],
            "text_color": "inherit",
            "background_color": "",
            "background_opacity": "1"
          },
        "id": uuid.uuid4()
      }

  FEATURE_PANEL_W_ICONS_AND_LINK_BTN_TPL = {
        "type": "feature_panel_w_icons_and_link_btn",
        "value": {
            "text_color": "inherit",
            "heading": "<p><b>Et harum</b> quidem rerum facilis est et expedita distinctio</p>",
            "features": [
                {"title": "<p><b>minima</b> veniama</p>", "paragraph": "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed iaculis ultrices ligula, sed.", "icon": "view-list"},
                {"title": "<p><b>minima</b> veniama</p>", "paragraph": "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed iaculis ultrices ligula, sed.", "icon": "search"},
                {"title": "<p>De juiste <b>veniama</b></p>", "paragraph": "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed iaculis ultrices ligula, sed.", "icon": "award-fill"}
              ],
            "button_link": {
                "text": "Lorem ipsum dolor sit amet.",
                "remark": "Lorem ipsum dolor sit amet.",
                "additional_remark": "Lorem ipsum dolor sit amet, consectetur adipiscing.",
                "url": "/loremipsum",
                "action_binding": "tap:box-aabbffdd-01.open",
                "rounded_corner": "0.25rem",
                "css_class": "transform_scale_09"
              },
            "background_image": None,
            "background_color": "#F3F3F3",
            "background_opacity": "1"
          },
        "id": uuid.uuid4()
      }

  MEDIUM_CONTENT_W_LINK_BTN_TPL1 = {
        "type": "medium_content_w_link_btn",
        "value": {
          "text_color": "inherit",
          "of_series": "consecutive",
          "heading": "<p><b>Et harum</b> quidem rerum facilis est et expedita distinctio</p>",
          "paragraph": "<p>Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat. Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur. Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt mollit anim id est laborum.</p>",
          "image": SAMPLE_MEDIUM_IMAGE1_ID,
          "image_position": "right",
          "background_color": "",
          "background_opacity": None,
          "button_link": {"text": "Lorem ipsum dolor sit amet.", "remark": "", "additional_remark": "", "url": "/loremipsum", "action_binding": "", "rounded_corner": "0.25rem", "css_class": ""}},
        "id": uuid.uuid4()
      }

  MEDIUM_CONTENT_W_LINK_BTN_TPL2 = {
        "type": "medium_content_w_link_btn",
        "value": {
          "text_color": "inherit",
          "of_series": "consecutive",
          # "heading": "<p><b>Et harum</b> quidem rerum facilis est et expedita distinctio</p>",
          "paragraph": "<p>Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat. Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur. Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt mollit anim id est laborum.</p>",
          "image": SAMPLE_MEDIUM_IMAGE2_ID,
          "image_position": "left",
          "background_color": "",
          "background_opacity": None,
          "button_link": {"text": "Lorem ipsum dolor sit amet.", "remark": "", "additional_remark": "", "url": "/loremipsum", "action_binding": "", "rounded_corner": "0.25rem", "css_class": ""}},
        "id": uuid.uuid4()
      }

  MEDIUM_CONTENT_W_ASIDE_IMAGES_AND_LINK_BTN_TPL = {
        "type": "medium_content_w_aside_images_and_link_btn",
        "value": {
            "text_color": "inherit",
            # "heading": "<p><b>Et harum</b> quidem rerum facilis est et expedita distinctio</p>",
            "paragraph": "<p>Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat. Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur. Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt mollit anim id est laborum.</p>",
            "left_image": SAMPLE_MEDIUM_IMAGE3_ID,
            "right_image": SAMPLE_MEDIUM_IMAGE3_ID,
            "background_color": "#FFFFFF",
            "background_opacity": "1",
            "button_link": {"text": "Lorem ipsum dolor sit amet.", "remark": "", "additional_remark": "", "url": "/loremipsum", "action_binding": "", "rounded_corner": "0.25rem", "css_class": ""}
          },
        "id": uuid.uuid4()
      }

  QAA_WITH_LINK_BTN_TPL = {
        "type": "qaa_with_link_btn",
        "value": {
            "heading": "Veelgestelde vragen",
            "topics": [
                  {
                    "question": "Nisi ut aliquid ex ea commodi consequatur?",
                    "answer": "<p>Quis autem vel eum iure reprehenderit qui in ea voluptate velit esse quam nihil molestiae consequatur, vel illum qui dolorem eum fugiat quo voluptas nulla pariatur.</p>"
                  },
                  {
                    "question": "Nisi ut aliquid ex ea commodi consequatur?",
                    "answer": "<p>Quis autem vel eum iure reprehenderit qui in ea voluptate velit esse quam nihil molestiae consequatur, vel illum qui dolorem eum fugiat quo voluptas nulla pariatur.</p>"
                  },
                  {
                    "question": "Nisi ut aliquid ex ea commodi consequatur?",
                    "answer": "<p>Quis autem vel eum iure reprehenderit qui in ea voluptate velit esse quam nihil molestiae consequatur, vel illum qui dolorem eum fugiat quo voluptas nulla pariatur.</p>"
                  },
                  {
                    "question": "Nisi ut aliquid ex ea commodi consequatur?",
                    "answer": "<p>Quis autem vel eum iure reprehenderit qui in ea voluptate velit esse quam nihil molestiae consequatur, vel illum qui dolorem eum fugiat quo voluptas nulla pariatur.</p>"
                  },
                ],
            "button_link": {"text": "Lorem ipsum dolor sit amet.", "remark": "", "additional_remark": "", "url": "/loremipsum", "action_binding": "", "rounded_corner": "0.25rem", "css_class": ""}
          },
        "id": uuid.uuid4()
      }

  IFRAME_CONTENT_POPUP_TPL = {
        "type": "iframe_content_popup",
        "value": {"iframe_source": SAMPLE_IFRAME_SOURCE},
        "id": uuid.uuid4()
      }

  INTRO_PANEL_W_LINK_BTN_TPL2 = {
        "type": "intro_panel_w_trigger_btn",
        "value": {
            "text_color": "inherit",
            "heading": "<p><b>Et harum</b> quidem rerum facilis</p>",
            "paragraph": "<p>Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat. Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur.</p>",
            "background_image": SAMPLE_BACKGROUND_IMAGE2_ID,
            "button_link": {
                "text": "Lorem ipsum dolor sit amet.",
                "remark": "Lorem ipsum dolor sit amet.",
                "additional_remark": "Lorem ipsum dolor sit amet, consectetur adipiscing.",
                "url": "",
                "action_binding": "tap:box-aabbffdd-01.open",
                "rounded_corner": "0.25rem",
                "css_class": "transform_scale_09"
              },
            "background_image_vertical_adjustment": -220,
            "background_color": "#000000",
            "background_opacity": "0.5"
          },
        "id": uuid.uuid4()
      }

  INTRO_PANEL_W_LINK_BTN_TPL3 = {
    "type": "intro_panel_w_link_btn_style3",
    "value": {
        "text_color": "var(--textbrightcolor)",
        "heading": "<p data-block-key=\"uxk4j\">Internet Marketing Unie</p>",
        "paragraph": "<p data-block-key=\"74p4t\">Het grootste online marketing platform van Nederland</p>",
        "button_link": {
            "text": "Start hier",
            "remark": "",
            "additional_remark": "",
            "url": "/tornado",
            "action_binding": "",
            "rounded_corner": "0.25rem",
            "css_class": ""
        },
        "background_image": SAMPLE_BACKGROUND_IMAGE3_ID,
        "background_color": "var(--darkbackground)",
        "background_opacity": "0.35"
    },
  }

  MEDIUM_CONTENT_W_PHOTO_CAROUSEL_A_TRIGGER_BTN_TPL1 = {
        "type": "medium_content_w_photo_carousel_a_trigger_btn",
        "value": {
            "text_color": "inherit",
            "of_series": "scattered",
            "heading": "<p>De Finibus Bonorum et Malorum</p>",
            "paragraph": "<p>At vero eos et accusamus et iusto odio dignissimos ducimus qui blanditiis praesentium voluptatum deleniti atque corrupti quos dolores et quas molestias excepturi sint occaecati cupiditate non provident, similique sunt in culpa qui officia deserunt mollitia animi, id est laborum et dolorum fuga. Et harum quidem rerum facilis est et expedita distinctio. Nam libero tempore, cum soluta nobis est eligendi optio cumque nihil impedit quo minus id quod maxime placeat facere possimus, omnis voluptas assumenda est, omnis dolor repellendus.</p>",
            "carousel": [SAMPLE_MEDIUM_IMAGE3_ID],
            "carousel_position": "right",
            "background_color": "#FFFFFF",
            "background_opacity": "0.5",
            "button_link": {
                "text": "Lorem ipsum dolor sit amet.",
                "remark": "Lorem ipsum dolor sit amet.",
                "additional_remark": "Lorem ipsum dolor sit amet, consectetur adipiscing.",
                "url": "/#",
                "action_binding": "",
                "rounded_corner": "1.25rem",
                "css_class": "transform_scale_10"
              }
          },
        "id": uuid.uuid4()
      }

  MEDIUM_CONTENT_W_PHOTO_CAROUSEL_A_TRIGGER_BTN_TPL2 = {
        "type": "medium_content_w_photo_carousel_a_trigger_btn",
        "value": {
            "text_color": "inherit",
            "of_series": "scattered",
            "heading": "<p>De Finibus Bonorum et Malorum</p>",
            "paragraph": "<p>At vero eos et accusamus et iusto odio dignissimos ducimus qui blanditiis praesentium voluptatum deleniti atque corrupti quos dolores et quas molestias excepturi sint occaecati cupiditate non provident, similique sunt in culpa qui officia deserunt mollitia animi, id est laborum et dolorum fuga. Et harum quidem rerum facilis est et expedita distinctio. Nam libero tempore, cum soluta nobis est eligendi optio cumque nihil impedit quo minus id quod maxime placeat facere possimus, omnis voluptas assumenda est, omnis dolor repellendus.</p>",
            "carousel": [SAMPLE_MEDIUM_IMAGE4_ID],
            "carousel_position": "left",
            "background_color": "#ECF2F8",
            "background_opacity": "0.5",
            "button_link": {
                "text": "Lorem ipsum dolor sit amet.",
                "remark": "Lorem ipsum dolor sit amet.",
                "additional_remark": "Lorem ipsum dolor sit amet, consectetur adipiscing.",
                "url": "/#",
                "action_binding": "",
                "rounded_corner": "1.25rem",
                "css_class": "transform_scale_10"
              }
          },
        "id": uuid.uuid4()
      }

  CUSTOMER_REVIEW_PANEL_TXT_ANIMATION = {
        "type": "customer_review_panel_txt_animation",
        "value": {
            "text_color": "inherit",
            "heading": "<p>In nec ipsum placerat, vulputate dolor sed, sagittis elit. Vivamus at metus vitae.</p>",
            "reviews": [
                {
                  "score": 5,
                  "comment": "<p> Donec vitae felis lectus. Cras sed volutpat libero. Integer ornare ornare ex quis pharetra. Pellentesque habitant morbi tristique senectus et netus et malesuada fames ac turpis egestas. Nullam finibus enim non nunc viverra sodales. Donec faucibus lorem at orci malesuada cursus in ut magna. In risus lorem, consectetur ornare tempor in, vehicula ut ipsum.</p>",
                  "author": "Lorem Ipsum"
                },
                {
                  "score": 4,
                  "comment": "<p> Donec vitae felis lectus. Cras sed volutpat libero. Integer ornare ornare ex quis pharetra. Pellentesque habitant morbi tristique senectus et netus et malesuada fames ac turpis egestas. Nullam finibus enim non nunc viverra sodales. Donec faucibus lorem at orci malesuada cursus in ut magna. In risus lorem, consectetur ornare tempor in, vehicula ut ipsum.</p>",
                  "author": "Lorem Ipsum"
                },
                {
                  "score": 5,
                  "comment": "<p> Donec vitae felis lectus. Cras sed volutpat libero. Integer ornare ornare ex quis pharetra. Pellentesque habitant morbi tristique senectus et netus et malesuada fames ac turpis egestas. Nullam finibus enim non nunc viverra sodales. Donec faucibus lorem at orci malesuada cursus in ut magna. In risus lorem, consectetur ornare tempor in, vehicula ut ipsum.</p>",
                  "author": "Lorem Ipsum"
                },
                {
                  "score": 5,
                  "comment": "<p> Donec vitae felis lectus. Cras sed volutpat libero. Integer ornare ornare ex quis pharetra. Pellentesque habitant morbi tristique senectus et netus et malesuada fames ac turpis egestas. Nullam finibus enim non nunc viverra sodales. Donec faucibus lorem at orci malesuada cursus in ut magna. In risus lorem, consectetur ornare tempor in, vehicula ut ipsum.</p>",
                  "author": "Lorem Ipsum"
                },
                {
                  "score": 4,
                  "comment": "<p> Donec vitae felis lectus. Cras sed volutpat libero. Integer ornare ornare ex quis pharetra. Pellentesque habitant morbi tristique senectus et netus et malesuada fames ac turpis egestas. Nullam finibus enim non nunc viverra sodales. Donec faucibus lorem at orci malesuada cursus in ut magna. In risus lorem, consectetur ornare tempor in, vehicula ut ipsum.</p>",
                  "author": "Lorem Ipsum"
                },
              ],
            "rating_start_color": "#F9A602",
            "background_color": "",
            "background_opacity": "1"
          },
        "id": uuid.uuid4()
      }

  PHOTO_PORFOLIO_CAROUSEL = {
        "type": "photo_porfolio_carousel",
        "value": {
            "text_color": "inherit",
            "heading": "<p>Projecten</p>",
            "button_link": {
                "text": "Lorem ipsum dolor sit amet.",
                "remark": "Lorem ipsum dolor sit amet.",
                "additional_remark": "Lorem ipsum dolor sit amet, consectetur adipiscing.",
                "url": "/#",
                "action_binding": "",
                "rounded_corner": "1.25rem",
                "css_class": "transform_scale_10"
              },
            "porfolio": [
                  {
                    "description": "<p>Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore magna aliqua.</p>",
                    "slide": [
                        {"type": "photo", "value": SAMPLE_CAROUSEL_PHOTO1_ID, "id": uuid.uuid4()},
                        {"type": "photo", "value": SAMPLE_CAROUSEL_PHOTO2_ID, "id": uuid.uuid4()},
                        {"type": "photo", "value": SAMPLE_CAROUSEL_PHOTO1_ID, "id": uuid.uuid4()}
                      ]
                  },
                  {
                    "description": "<p>Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore magna aliqua.</p>",
                    "slide": [
                        {"type": "photo", "value": SAMPLE_CAROUSEL_PHOTO2_ID, "id": uuid.uuid4()},
                        {"type": "photo", "value": SAMPLE_CAROUSEL_PHOTO1_ID, "id": uuid.uuid4()},
                        {"type": "photo", "value": SAMPLE_CAROUSEL_PHOTO2_ID, "id": uuid.uuid4()},
                        {"type": "photo", "value": SAMPLE_CAROUSEL_PHOTO1_ID, "id": uuid.uuid4()}
                      ]
                  },
                  {
                    "description": "<p>Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore magna aliqua.</p>",
                    "slide": [
                        {"type": "photo", "value": SAMPLE_CAROUSEL_PHOTO2_ID, "id": uuid.uuid4()},
                        {"type": "photo", "value": SAMPLE_CAROUSEL_PHOTO1_ID, "id": uuid.uuid4()}
                      ]
                  }
              ],
            "background_color": "#F3F3F3",
            "background_opacity": "0.69"
          },
        "id": uuid.uuid4()
      }

  LANDMARK_RECORD_BAR = {
    "type": "landmark_record_bar",
    "value": {
        "records": [
            {
                "type": "item",
                "value": { "text": "11 jaar", "paragraph": "<p data-block-key=\"4z57d\">Toonaangevend in online marketing</p>" },
                "id": "8d64ada7-9f3f-44b8-97fe-fba042c260d3"
            },
            {
                "type": "item",
                "value": {"text": "50.000+", "paragraph": "<p data-block-key=\"090cz\">Trouwe volgers</p>"},
                "id": "d36eb289-f4f7-475e-bc90-8ea14097cc2e"
            },
            {
                "type": "item",
                "value": {"text": "1.400+", "paragraph": "<p data-block-key=\"ksgcv\">Online marketing blogs</p>"},
                "id": "02ca6b29-e518-4917-8800-8f6445277b38"
            }
        ],
        "background_color": "var(--highlightbackground1)",
        "background_opacity": "1"
    },
    "id": uuid.uuid4()
  }

  WEBSITE_FEATURES_PANEL = {
    "type": "website_features_panel",
    "value": {
        "features": [
            {
                "type": "item",
                "value": {"title": "Boeken", "paragraph": "<p data-block-key=\"k6sgw\">Online marketing boeken en gratis te downloaden e-books / handleidingen.</p>", "link_text": "Lees", "link_url": "/e-books", "link_icon": "book-half"},
                "id": uuid.uuid4()
            },
            {
                "type": "item",
                "value": {"title": "Cursussen", "paragraph": "<p data-block-key=\"7l87s\">School jezelf om tot een ware internet marketing expert met onze cursussen.</p>", "link_text": "Kijk", "link_url": "/cursussen", "link_icon": "camera-video"},
                "id": uuid.uuid4()
            },
            {
                "type": "item",
                "value": {"title": "Podcast", "paragraph": "<p data-block-key=\"nn4d1\">Laat je wekelijks inspireren door Tonny Loorbach en Martijn van Tongeren.</p>", "link_text": "Luister", "link_url": "/podcast", "link_icon": "mic-fill"},
                "id": uuid.uuid4()
            },
            {
                "type": "item",
                "value": {"title": "IMU+", "paragraph": "<p data-block-key=\"9x7el\">Word lid van de IMU en ontvang al onze cursussen + community + coaching.</p>", "link_text": "Doe mee", "link_url": "/plus", "link_icon": "people-fill"},
                "id": uuid.uuid4()
            },
            {
                "type": "item",
                "value": {"title": "Diensten", "paragraph": "<p data-block-key=\"zswh1\">Je online marketing uitbesteden? Ga de samenwerking met ons aan.</p>", "link_text": "Werk samen", "link_url": "/diensten", "link_icon": "server"},
                "id": uuid.uuid4()
            },
            {
                "type": "item",
                "value": {"title": "Software", "paragraph": "<p data-block-key=\"zd1sb\">Krachtige tools en software om op te schalen en te automatiseren.</p>", "link_text": "Gebruik", "link_url": "/software", "link_icon": "tools"},
                "id": uuid.uuid4()
            }
        ],
        "background_color": "",
        "background_opacity": "0.0"
    },
    "id": uuid.uuid4()
  }

  INTRO_PANEL_W_LINK_BTN_TPL3_2 = {
        "type": "intro_panel_w_link_btn",
        "value": {
            "text_color": "inherit",
            "heading": "<p data-block-key=\"7ofpa\">Over de Internet Marketing Unie</p>",
            "paragraph": "<p data-block-key=\"i1wex\">De Internet Marketing Unie van Tonny Loorbach en Martijn van Tongeren is sinds 2010 d\u00e9 hotspot online voor de beste internet marketing tips, trends, technieken en software. Met de IMU kan werkelijk waar iedereen zelfstandig en succesvol internetondernemer worden. De IMU is er om jou als ondernemer te helpen groeien via het internet. Dat doen we door de beste tips en nieuwste online marketing trends te delen via onze e-books, blogs, video\u2019s en trainingen. Daarnaast is het onze missie om ondernemers te verbinden binnen onze bruisende IMU Community. Ook faciliteren we jou, middels onze Phoenix Software om je website bezoekers, conversie, automatisering en daarmee je vrijheid als ondernemer te vergroten.</p>",
            "button_link": {
                "text": "Meer over de IMU",
                "remark": "",
                "additional_remark": "",
                "url": "/over-ons",
                "action_binding": "",
                "rounded_corner": "0.25rem",
                "css_class": ""
            },
            "background_image": SAMPLE_BACKGROUND_IMAGE4_ID,
            "background_color": "var(--darkbackground)",
            "background_opacity": "0.65",
            "layout": "one_column_left_content"
        },
        "id": uuid.uuid4()
    }

  CUSTOMER_REVIEW_PANEL_TXT_ANIMATION_TPL3 = {
    "type": "customer_review_panel_txt_animation",
    "value": {
        "text_color": "inherit",
        "heading": "",
        "reviews": [
            {
                "type": "item",
                "value": {
                    "comment": "<p data-block-key=\"u068c\">Liber legimus at eum, est ei illum fierent voluptatum, ut vix rebum luptatum maluisset. Pro ei quodsi vocibus, probo epicurei scribentur an cum, no pro pertinacia inciderint. Vim saepe alienum te. Reque convenire ei pri. Liber latine insolens sea et.</p>",
                    "author": "Jil De Jong",
                    "score": 5,
                    "author_photo": SAMPLE_AVATAR_PHOTO_ID
                },
                "id": uuid.uuid4()
            },
            {
                "type": "item",
                "value": {
                    "comment": "<p data-block-key=\"g8oj9\">Liber legimus at eum, est ei illum fierent voluptatum, ut vix rebum luptatum maluisset. Pro ei quodsi vocibus, probo epicurei scribentur an cum, no pro pertinacia inciderint. Vim saepe alienum te. Reque convenire ei pri. Liber latine insolens sea et.</p>",
                    "author": "Jil De Jong",
                    "score": 5,
                    "author_photo": SAMPLE_AVATAR_PHOTO_ID
                },
                "id": uuid.uuid4()
            },
            {
                "type": "item",
                "value": {
                    "comment": "<p data-block-key=\"ag63n\">Liber legimus at eum, est ei illum fierent voluptatum, ut vix rebum luptatum maluisset. Pro ei quodsi vocibus, probo epicurei scribentur an cum, no pro pertinacia inciderint. Vim saepe alienum te. Reque convenire ei pri. Liber latine insolens sea et.</p>",
                    "author": "Jil De Jong",
                    "score": 5,
                    "author_photo": SAMPLE_AVATAR_PHOTO_ID
                },
                "id": uuid.uuid4()
            },
            {
                "type": "item",
                "value": {
                    "comment": "<p data-block-key=\"3l51v\">Liber legimus at eum, est ei illum fierent voluptatum, ut vix rebum luptatum maluisset. Pro ei quodsi vocibus, probo epicurei scribentur an cum, no pro pertinacia inciderint. Vim saepe alienum te. Reque convenire ei pri. Liber latine insolens sea et.</p>",
                    "author": "Jil De Jong",
                    "score": 5,
                    "author_photo": SAMPLE_AVATAR_PHOTO_ID
                },
                "id": uuid.uuid4()
            },
            {
                "type": "item",
                "value": {
                    "comment": "<p data-block-key=\"38bw4\">Liber legimus at eum, est ei illum fierent voluptatum, ut vix rebum luptatum maluisset. Pro ei quodsi vocibus, probo epicurei scribentur an cum, no pro pertinacia inciderint. Vim saepe alienum te. Reque convenire ei pri. Liber latine insolens sea et.</p>",
                    "author": "Jil De Jong",
                    "score": 5,
                    "author_photo": SAMPLE_AVATAR_PHOTO_ID
                },
                "id": uuid.uuid4()
            },
            {
                "type": "item",
                "value": {
                    "comment": "<p data-block-key=\"iloui\">Liber legimus at eum, est ei illum fierent voluptatum, ut vix rebum luptatum maluisset. Pro ei quodsi vocibus, probo epicurei scribentur an cum, no pro pertinacia inciderint. Vim saepe alienum te. Reque convenire ei pri. Liber latine insolens sea et.</p>",
                    "author": "Jil De Jong",
                    "score": 5,
                    "author_photo": SAMPLE_AVATAR_PHOTO_ID
                },
                "id": uuid.uuid4()
            }
        ],
        "rating_start_color": "#F9A602",
        "background_color": "var(--highlightbackground1)",
        "background_opacity": "1"
    },
    "id": uuid.uuid4()
  }

  STREAMFIELD_THEME1_BODY_TEMPLATE = [
      BACKGROUND_IMAGE_LAYER_TPL,
      INTRO_PANEL_W_LINK_BTN_TPL,
      FEATURE_LIST_W_ICONS_TPL,
      FEATURE_PANEL_W_ICONS_AND_LINK_BTN_TPL,
      MEDIUM_CONTENT_W_LINK_BTN_TPL1,
      MEDIUM_CONTENT_W_LINK_BTN_TPL2,
      MEDIUM_CONTENT_W_ASIDE_IMAGES_AND_LINK_BTN_TPL,
      QAA_WITH_LINK_BTN_TPL,
    ]

  STREAMFIELD_THEME2_BODY_TEMPLATE = [
        IFRAME_CONTENT_POPUP_TPL,
        INTRO_PANEL_W_LINK_BTN_TPL2,
        MEDIUM_CONTENT_W_PHOTO_CAROUSEL_A_TRIGGER_BTN_TPL1,
        MEDIUM_CONTENT_W_PHOTO_CAROUSEL_A_TRIGGER_BTN_TPL2,
        CUSTOMER_REVIEW_PANEL_TXT_ANIMATION,
        PHOTO_PORFOLIO_CAROUSEL,
      ]

  STREAMFIELD_THEME3_BODY_TEMPLATE = [
        INTRO_PANEL_W_LINK_BTN_TPL3,
        LANDMARK_RECORD_BAR,
        WEBSITE_FEATURES_PANEL,
        INTRO_PANEL_W_LINK_BTN_TPL3_2,
        CUSTOMER_REVIEW_PANEL_TXT_ANIMATION_TPL3,

      ]

  return STREAMFIELD_THEME1_BODY_TEMPLATE, STREAMFIELD_THEME2_BODY_TEMPLATE, STREAMFIELD_THEME3_BODY_TEMPLATE
