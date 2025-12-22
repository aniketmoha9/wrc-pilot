export const $Body_Fan_Poll_create_poll = {
  properties: {
    question: {
      type: "string",
      isRequired: true,
    },
    options: {
      type: "array",
      contains: {
        type: "string",
      },
      isRequired: true,
    },
  },
} as const;

export const $Body_Login_login_access_token = {
  properties: {
    grant_type: {
      type: "any-of",
      contains: [
        {
          type: "string",
          pattern: "^password$",
        },
        {
          type: "null",
        },
      ],
    },
    username: {
      type: "string",
      isRequired: true,
    },
    password: {
      type: "string",
      isRequired: true,
      format: "password",
    },
    scope: {
      type: "string",
      default: "",
    },
    client_id: {
      type: "any-of",
      contains: [
        {
          type: "string",
        },
        {
          type: "null",
        },
      ],
    },
    client_secret: {
      type: "any-of",
      contains: [
        {
          type: "string",
        },
        {
          type: "null",
        },
      ],
    },
  },
} as const;

export const $CarItem = {
  properties: {
    id: {
      type: "string",
      isRequired: true,
      format: "uuid",
    },
    name: {
      type: "string",
      isRequired: true,
    },
    meta_data: {
      type: "any-of",
      contains: [
        {
          type: "dictionary",
          contains: {
            type: "string",
          },
        },
        {
          type: "null",
        },
      ],
    },
    created_at: {
      type: "string",
      isRequired: true,
      format: "date-time",
    },
    updated_at: {
      type: "string",
      isRequired: true,
      format: "date-time",
    },
  },
} as const;

export const $CarListResponse = {
  properties: {
    cars: {
      type: "array",
      contains: {
        type: "CarItem",
      },
      isRequired: true,
    },
  },
} as const;

export const $ChatRequest = {
  properties: {
    query: {
      type: "string",
      isRequired: true,
    },
    agent_id: {
      type: "any-of",
      contains: [
        {
          type: "string",
        },
        {
          type: "null",
        },
      ],
    },
    thread_id: {
      type: "any-of",
      contains: [
        {
          type: "string",
        },
        {
          type: "null",
        },
      ],
    },
  },
} as const;

export const $DriverItem = {
  properties: {
    id: {
      type: "string",
      isRequired: true,
      format: "uuid",
    },
    full_name: {
      type: "string",
      isRequired: true,
    },
    image_url: {
      type: "any-of",
      contains: [
        {
          type: "string",
        },
        {
          type: "null",
        },
      ],
      isRequired: true,
    },
    overall_driving_styles: {
      type: "any-of",
      contains: [
        {
          type: "dictionary",
          contains: {
            type: "string",
          },
        },
        {
          type: "null",
        },
      ],
    },
    meta_data: {
      type: "any-of",
      contains: [
        {
          type: "dictionary",
          contains: {
            type: "string",
          },
        },
        {
          type: "null",
        },
      ],
    },
    created_at: {
      type: "string",
      isRequired: true,
      format: "date-time",
    },
    updated_at: {
      type: "string",
      isRequired: true,
      format: "date-time",
    },
  },
} as const;

export const $DriverListResponse = {
  properties: {
    drivers: {
      type: "array",
      contains: {
        type: "DriverItem",
      },
      isRequired: true,
    },
  },
} as const;

export const $DriverRallyResponse = {
  properties: {
    driver_id: {
      type: "string",
      isRequired: true,
      format: "uuid",
    },
    rally_id: {
      type: "string",
      isRequired: true,
      format: "uuid",
    },
    driver_name: {
      type: "string",
      isRequired: true,
    },
    driver_image: {
      type: "any-of",
      contains: [
        {
          type: "string",
        },
        {
          type: "null",
        },
      ],
    },
    overall_driving_styles: {
      type: "dictionary",
      contains: {
        properties: {},
      },
      default: {},
    },
    meta_data: {
      type: "dictionary",
      contains: {
        properties: {},
      },
      default: {},
    },
    rally_specific_driving_styles: {
      type: "dictionary",
      contains: {
        properties: {},
      },
      default: {},
    },
  },
} as const;

export const $DriverSeasonResponse = {
  properties: {
    driver_id: {
      type: "string",
      isRequired: true,
      format: "uuid",
    },
    driver_name: {
      type: "string",
      isRequired: true,
    },
    driver_image: {
      type: "any-of",
      contains: [
        {
          type: "string",
        },
        {
          type: "null",
        },
      ],
    },
    overall_driving_styles: {
      type: "dictionary",
      contains: {
        properties: {},
      },
      default: {},
    },
    meta_data: {
      type: "dictionary",
      contains: {
        properties: {},
      },
      default: {},
    },
  },
} as const;

export const $DriverStageResponse = {
  properties: {
    driver_id: {
      type: "string",
      isRequired: true,
      format: "uuid",
    },
    stage_id: {
      type: "string",
      isRequired: true,
      format: "uuid",
    },
    driver_name: {
      type: "string",
      isRequired: true,
    },
    driver_image: {
      type: "any-of",
      contains: [
        {
          type: "string",
        },
        {
          type: "null",
        },
      ],
    },
    overall_driving_styles: {
      type: "dictionary",
      contains: {
        properties: {},
      },
      default: {},
    },
    meta_data: {
      type: "dictionary",
      contains: {
        properties: {},
      },
      default: {},
    },
    stage_specific_driving_styles: {
      type: "dictionary",
      contains: {
        properties: {},
      },
      default: {},
    },
    roi_specific_driving_styles: {
      type: "dictionary",
      contains: {
        properties: {},
      },
      default: {},
    },
  },
} as const;

export const $HTTPValidationError = {
  properties: {
    detail: {
      type: "array",
      contains: {
        type: "ValidationError",
      },
    },
  },
} as const;

export const $Message = {
  properties: {
    message: {
      type: "string",
      isRequired: true,
    },
  },
} as const;

export const $NewsItem = {
  properties: {
    id: {
      type: "string",
      isRequired: true,
      format: "uuid",
    },
    title: {
      type: "string",
      isRequired: true,
    },
    content: {
      type: "string",
      isRequired: true,
    },
    image_url: {
      type: "string",
      isRequired: true,
    },
    tags: {
      type: "any-of",
      contains: [
        {
          type: "array",
          contains: {
            type: "string",
          },
        },
        {
          type: "null",
        },
      ],
    },
    published_date: {
      type: "string",
      isRequired: true,
      format: "date-time",
    },
  },
} as const;

export const $NewsListResponse = {
  properties: {
    news: {
      type: "array",
      contains: {
        type: "NewsItem",
      },
      isRequired: true,
    },
  },
} as const;

export const $NewsSummary = {
  properties: {
    id: {
      type: "string",
      isRequired: true,
      format: "uuid",
    },
    genai_summary: {
      type: "string",
      isRequired: true,
    },
    tags: {
      type: "any-of",
      contains: [
        {
          type: "array",
          contains: {
            type: "string",
          },
        },
        {
          type: "null",
        },
      ],
    },
    published_date: {
      type: "string",
      isRequired: true,
      format: "date-time",
    },
  },
} as const;

export const $OptionVoterItem = {
  properties: {
    vote_id: {
      type: "string",
      isRequired: true,
      format: "uuid",
    },
    user_id: {
      type: "string",
      isRequired: true,
      format: "uuid",
    },
    user_name: {
      type: "any-of",
      contains: [
        {
          type: "string",
        },
        {
          type: "null",
        },
      ],
      isRequired: true,
    },
    user_email: {
      type: "any-of",
      contains: [
        {
          type: "string",
        },
        {
          type: "null",
        },
      ],
      isRequired: true,
    },
    voted_at: {
      type: "string",
      isRequired: true,
      format: "date-time",
    },
  },
} as const;

export const $OptionVoterListResponse = {
  properties: {
    option: {
      type: "string",
      isRequired: true,
    },
    total_voters: {
      type: "number",
      isRequired: true,
    },
    users: {
      type: "array",
      contains: {
        type: "OptionVoterItem",
      },
      isRequired: true,
    },
  },
} as const;

export const $PollDetailResponse = {
  properties: {
    poll: {
      type: "PollItem",
      isRequired: true,
    },
    options: {
      type: "array",
      contains: {
        type: "PollOptionItem",
      },
      isRequired: true,
    },
  },
} as const;

export const $PollItem = {
  properties: {
    id: {
      type: "string",
      isRequired: true,
      format: "uuid",
    },
    question: {
      type: "string",
      isRequired: true,
    },
    created_at: {
      type: "string",
      isRequired: true,
      format: "date-time",
    },
    updated_at: {
      type: "string",
      isRequired: true,
      format: "date-time",
    },
    expires_at: {
      type: "string",
      isRequired: true,
      format: "date-time",
    },
  },
} as const;

export const $PollListResponse = {
  properties: {
    polls: {
      type: "array",
      contains: {
        type: "PollItem",
      },
      isRequired: true,
    },
  },
} as const;

export const $PollOptionItem = {
  properties: {
    id: {
      type: "string",
      isRequired: true,
      format: "uuid",
    },
    text: {
      type: "string",
      isRequired: true,
    },
  },
} as const;

export const $PollResultItem = {
  properties: {
    option_id: {
      type: "string",
      isRequired: true,
      format: "uuid",
    },
    option_text: {
      type: "string",
      isRequired: true,
    },
    votes: {
      type: "number",
      isRequired: true,
    },
  },
} as const;

export const $PollResultsResponse = {
  properties: {
    poll: {
      type: "string",
      isRequired: true,
    },
    expires_at: {
      type: "string",
      isRequired: true,
      format: "date-time",
    },
    results: {
      type: "array",
      contains: {
        type: "PollResultItem",
      },
      isRequired: true,
    },
  },
} as const;

export const $PollVoteResponse = {
  properties: {
    message: {
      type: "string",
      isRequired: true,
    },
    option_id: {
      type: "string",
      isRequired: true,
    },
    vote_id: {
      type: "string",
      isRequired: true,
    },
  },
} as const;

export const $PollVoterItem = {
  properties: {
    vote_id: {
      type: "string",
      isRequired: true,
      format: "uuid",
    },
    user_id: {
      type: "string",
      isRequired: true,
      format: "uuid",
    },
    user_name: {
      type: "any-of",
      contains: [
        {
          type: "string",
        },
        {
          type: "null",
        },
      ],
      isRequired: true,
    },
    user_email: {
      type: "any-of",
      contains: [
        {
          type: "string",
        },
        {
          type: "null",
        },
      ],
      isRequired: true,
    },
    option_id: {
      type: "string",
      isRequired: true,
      format: "uuid",
    },
    option_text: {
      type: "string",
      isRequired: true,
    },
    voted_at: {
      type: "string",
      isRequired: true,
      format: "date-time",
    },
  },
} as const;

export const $PollVoterListResponse = {
  properties: {
    poll: {
      type: "string",
      isRequired: true,
    },
    total_voters: {
      type: "number",
      isRequired: true,
    },
    voters: {
      type: "array",
      contains: {
        type: "PollVoterItem",
      },
      isRequired: true,
    },
  },
} as const;

export const $RallyItem = {
  properties: {
    id: {
      type: "string",
      isRequired: true,
      format: "uuid",
    },
    name: {
      type: "string",
      isRequired: true,
    },
    status: {
      type: "string",
      isRequired: true,
    },
    genai_summary: {
      type: "string",
      isRequired: true,
    },
    meta_data: {
      type: "any-of",
      contains: [
        {
          type: "dictionary",
          contains: {
            type: "string",
          },
        },
        {
          type: "null",
        },
      ],
    },
    created_at: {
      type: "string",
      isRequired: true,
      format: "date-time",
    },
    updated_at: {
      type: "string",
      isRequired: true,
      format: "date-time",
    },
  },
} as const;

export const $RallyListResponse = {
  properties: {
    rallies: {
      type: "array",
      contains: {
        type: "RallyItem",
      },
      isRequired: true,
    },
  },
} as const;

export const $SeasonItem = {
  properties: {
    id: {
      type: "string",
      isRequired: true,
      format: "uuid",
    },
    year: {
      type: "number",
      isRequired: true,
    },
  },
} as const;

export const $SeasonListResponse = {
  properties: {
    seasons: {
      type: "array",
      contains: {
        type: "SeasonItem",
      },
      isRequired: true,
    },
  },
} as const;

export const $StageBase = {
  properties: {
    id: {
      type: "string",
      isRequired: true,
      format: "uuid",
    },
    name: {
      type: "string",
      isRequired: true,
    },
  },
} as const;

export const $StageCarItem = {
  properties: {
    id: {
      type: "string",
      isRequired: true,
      format: "uuid",
    },
    name: {
      type: "string",
      isRequired: true,
    },
    meta_data: {
      type: "any-of",
      contains: [
        {
          type: "dictionary",
          contains: {
            type: "string",
          },
        },
        {
          type: "null",
        },
      ],
    },
    created_at: {
      type: "string",
      isRequired: true,
      format: "date-time",
    },
    updated_at: {
      type: "string",
      isRequired: true,
      format: "date-time",
    },
  },
} as const;

export const $StageDriverTelemetry = {
  properties: {
    telemetry_id: {
      type: "string",
      isRequired: true,
    },
    driver_id: {
      type: "string",
      isRequired: true,
    },
    data_points: {
      type: "array",
      contains: {
        type: "TelemetryDataPoint",
      },
      isRequired: true,
    },
    original_count: {
      type: "number",
      isRequired: true,
    },
    returned_count: {
      type: "number",
      isRequired: true,
    },
  },
} as const;

export const $StageItem = {
  properties: {
    id: {
      type: "string",
      isRequired: true,
      format: "uuid",
    },
    name: {
      type: "string",
      isRequired: true,
    },
    meta_data: {
      type: "any-of",
      contains: [
        {
          type: "dictionary",
          contains: {
            type: "string",
          },
        },
        {
          type: "null",
        },
      ],
    },
    track_data: {
      type: "any-of",
      contains: [
        {
          type: "dictionary",
          contains: {
            type: "dictionary",
            contains: {
              type: "string",
            },
          },
        },
        {
          type: "null",
        },
      ],
    },
    roi_segmentation: {
      type: "any-of",
      contains: [
        {
          type: "dictionary",
          contains: {
            type: "string",
          },
        },
        {
          type: "null",
        },
      ],
    },
    created_at: {
      type: "string",
      isRequired: true,
      format: "date-time",
    },
    updated_at: {
      type: "string",
      isRequired: true,
      format: "date-time",
    },
  },
} as const;

export const $StageListResponse = {
  properties: {
    stages: {
      type: "array",
      contains: {
        type: "StageItem",
      },
      isRequired: true,
    },
  },
} as const;

export const $StageListResponseWithRally = {
  properties: {
    stages: {
      type: "array",
      contains: {
        type: "StageWithRallyItem",
      },
      isRequired: true,
    },
  },
} as const;

export const $StageTelemetryResponse = {
  properties: {
    stage_id: {
      type: "string",
      isRequired: true,
    },
    drivers: {
      type: "array",
      contains: {
        type: "StageDriverTelemetry",
      },
      isRequired: true,
    },
    total_drivers: {
      type: "number",
      isRequired: true,
    },
  },
} as const;

export const $StageWithCarsItem = {
  properties: {
    stage_id: {
      type: "string",
      isRequired: true,
      format: "uuid",
    },
    stage_name: {
      type: "string",
      isRequired: true,
    },
    cars: {
      type: "array",
      contains: {
        type: "StageCarItem",
      },
      isRequired: true,
    },
  },
} as const;

export const $StageWithCarsListResponse = {
  properties: {
    stages: {
      type: "array",
      contains: {
        type: "StageWithCarsItem",
      },
      isRequired: true,
    },
  },
} as const;

export const $StageWithRallyItem = {
  properties: {
    id: {
      type: "string",
      isRequired: true,
      format: "uuid",
    },
    name: {
      type: "string",
      isRequired: true,
    },
    meta_data: {
      type: "any-of",
      contains: [
        {
          type: "dictionary",
          contains: {
            type: "string",
          },
        },
        {
          type: "null",
        },
      ],
    },
    track_data: {
      type: "any-of",
      contains: [
        {
          type: "dictionary",
          contains: {
            type: "dictionary",
            contains: {
              type: "string",
            },
          },
        },
        {
          type: "null",
        },
      ],
    },
    roi_segmentation: {
      type: "any-of",
      contains: [
        {
          type: "dictionary",
          contains: {
            type: "string",
          },
        },
        {
          type: "null",
        },
      ],
    },
    created_at: {
      type: "string",
      isRequired: true,
      format: "date-time",
    },
    updated_at: {
      type: "string",
      isRequired: true,
      format: "date-time",
    },
    rally_id: {
      type: "string",
      isRequired: true,
      format: "uuid",
    },
  },
} as const;

export const $TelemetryDataPoint = {
  properties: {
    telemetry_id: {
      type: "string",
      isRequired: true,
    },
    time: {
      type: "number",
      isRequired: true,
    },
    lat: {
      type: "any-of",
      contains: [
        {
          type: "number",
        },
        {
          type: "null",
        },
      ],
      isRequired: true,
    },
    lon: {
      type: "any-of",
      contains: [
        {
          type: "number",
        },
        {
          type: "null",
        },
      ],
      isRequired: true,
    },
    altitude: {
      type: "any-of",
      contains: [
        {
          type: "number",
        },
        {
          type: "null",
        },
      ],
      isRequired: true,
    },
    elapsed_time_s: {
      type: "number",
      isRequired: true,
    },
    p_f_brake_bar: {
      type: "number",
      isRequired: true,
    },
    p_r_brake_bar: {
      type: "number",
      isRequired: true,
    },
    pps_100_pct: {
      type: "number",
      isRequired: true,
    },
    rpm: {
      type: "number",
      isRequired: true,
    },
    sy_ac_s_vehicle_kph: {
      type: "number",
      isRequired: true,
    },
    sy_x_dist_stage_km: {
      type: "number",
      isRequired: true,
    },
    x_brake_mc_hand_mm: {
      type: "number",
      isRequired: true,
    },
    x_gear_pos: {
      type: "number",
      isRequired: true,
    },
    x_steer_angle_deg: {
      type: "number",
      isRequired: true,
    },
    p_f_brake_bar_norm: {
      type: "number",
      isRequired: true,
    },
    pss_norm: {
      type: "number",
      isRequired: true,
    },
    handbrake_norm: {
      type: "number",
      isRequired: true,
    },
    gear: {
      type: "number",
      isRequired: true,
    },
    speed: {
      type: "number",
      isRequired: true,
    },
    throttle: {
      type: "number",
      isRequired: true,
    },
    brake: {
      type: "number",
      isRequired: true,
    },
    acc_lon: {
      type: "number",
      isRequired: true,
    },
    acc_lat: {
      type: "number",
      isRequired: true,
    },
    acc_z: {
      type: "number",
      isRequired: true,
    },
  },
} as const;

export const $TelemetryItem = {
  properties: {
    id: {
      type: "string",
      isRequired: true,
      format: "uuid",
    },
    meta_data: {
      type: "any-of",
      contains: [
        {
          type: "dictionary",
          contains: {
            type: "string",
          },
        },
        {
          type: "null",
        },
      ],
    },
    created_at: {
      type: "string",
      isRequired: true,
      format: "date-time",
    },
    updated_at: {
      type: "string",
      isRequired: true,
      format: "date-time",
    },
  },
} as const;

export const $TelemetryItems = {
  properties: {
    telemetry: {
      type: "array",
      contains: {
        type: "TelemetryItem",
      },
      isRequired: true,
    },
  },
} as const;

export const $Token = {
  properties: {
    access_token: {
      type: "string",
      isRequired: true,
    },
    token_type: {
      type: "string",
      default: "bearer",
    },
  },
} as const;

export const $UpdatePassword = {
  properties: {
    current_password: {
      type: "string",
      isRequired: true,
      maxLength: 40,
      minLength: 8,
    },
    new_password: {
      type: "string",
      isRequired: true,
      maxLength: 40,
      minLength: 8,
    },
  },
} as const;

export const $UserCreate = {
  properties: {
    email: {
      type: "string",
      isRequired: true,
      format: "email",
      maxLength: 255,
    },
    is_active: {
      type: "boolean",
      default: true,
    },
    is_superuser: {
      type: "boolean",
      default: false,
    },
    full_name: {
      type: "any-of",
      contains: [
        {
          type: "string",
          maxLength: 255,
        },
        {
          type: "null",
        },
      ],
    },
    password: {
      type: "string",
      isRequired: true,
      maxLength: 40,
      minLength: 8,
    },
  },
} as const;

export const $UserPublic = {
  properties: {
    email: {
      type: "string",
      isRequired: true,
      format: "email",
      maxLength: 255,
    },
    is_active: {
      type: "boolean",
      default: true,
    },
    is_superuser: {
      type: "boolean",
      default: false,
    },
    full_name: {
      type: "any-of",
      contains: [
        {
          type: "string",
          maxLength: 255,
        },
        {
          type: "null",
        },
      ],
    },
    id: {
      type: "string",
      isRequired: true,
      format: "uuid",
    },
  },
} as const;

export const $UserRegister = {
  properties: {
    email: {
      type: "string",
      isRequired: true,
      format: "email",
      maxLength: 255,
    },
    password: {
      type: "string",
      isRequired: true,
      maxLength: 40,
      minLength: 8,
    },
    full_name: {
      type: "any-of",
      contains: [
        {
          type: "string",
          maxLength: 255,
        },
        {
          type: "null",
        },
      ],
    },
    access_password: {
      type: "any-of",
      contains: [
        {
          type: "string",
          maxLength: 255,
        },
        {
          type: "null",
        },
      ],
    },
  },
} as const;

export const $UserUpdate = {
  properties: {
    email: {
      type: "any-of",
      contains: [
        {
          type: "string",
          format: "email",
          maxLength: 255,
        },
        {
          type: "null",
        },
      ],
    },
    is_active: {
      type: "boolean",
      default: true,
    },
    is_superuser: {
      type: "boolean",
      default: false,
    },
    full_name: {
      type: "any-of",
      contains: [
        {
          type: "string",
          maxLength: 255,
        },
        {
          type: "null",
        },
      ],
    },
    password: {
      type: "any-of",
      contains: [
        {
          type: "string",
          maxLength: 40,
          minLength: 8,
        },
        {
          type: "null",
        },
      ],
    },
  },
} as const;

export const $UserUpdateMe = {
  properties: {
    full_name: {
      type: "any-of",
      contains: [
        {
          type: "string",
          maxLength: 255,
        },
        {
          type: "null",
        },
      ],
    },
    email: {
      type: "any-of",
      contains: [
        {
          type: "string",
          format: "email",
          maxLength: 255,
        },
        {
          type: "null",
        },
      ],
    },
  },
} as const;

export const $UsersPublic = {
  properties: {
    data: {
      type: "array",
      contains: {
        type: "UserPublic",
      },
      isRequired: true,
    },
    count: {
      type: "number",
      isRequired: true,
    },
  },
} as const;

export const $ValidationError = {
  properties: {
    loc: {
      type: "array",
      contains: {
        type: "any-of",
        contains: [
          {
            type: "string",
          },
          {
            type: "number",
          },
        ],
      },
      isRequired: true,
    },
    msg: {
      type: "string",
      isRequired: true,
    },
    type: {
      type: "string",
      isRequired: true,
    },
  },
} as const;
