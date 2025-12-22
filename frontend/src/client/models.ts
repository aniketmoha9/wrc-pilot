export type Body_Fan_Poll_create_poll = {
  question: string;
  options: Array<string>;
};

export type Body_Login_login_access_token = {
  grant_type?: string | null;
  username: string;
  password: string;
  scope?: string;
  client_id?: string | null;
  client_secret?: string | null;
};

export type CarItem = {
  id: string;
  name: string;
  meta_data?: Record<string, string> | null;
  created_at: string;
  updated_at: string;
};

export type CarListResponse = {
  cars: Array<CarItem>;
};

export type ChatRequest = {
  query: string;
  agent_id?: string | null;
  thread_id?: string | null;
};

export type DriverItem = {
  id: string;
  full_name: string;
  image_url: string | null;
  overall_driving_styles?: Record<string, string> | null;
  meta_data?: Record<string, string> | null;
  created_at: string;
  updated_at: string;
};

export type DriverListResponse = {
  drivers: Array<DriverItem>;
};

export type DriverRallyResponse = {
  driver_id: string;
  rally_id: string;
  driver_name: string;
  driver_image?: string | null;
  overall_driving_styles?: Record<string, unknown>;
  meta_data?: Record<string, unknown>;
  rally_specific_driving_styles?: Record<string, unknown>;
};

export type DriverSeasonResponse = {
  driver_id: string;
  driver_name: string;
  driver_image?: string | null;
  overall_driving_styles?: Record<string, unknown>;
  meta_data?: Record<string, unknown>;
};

export type DriverStageResponse = {
  driver_id: string;
  stage_id: string;
  driver_name: string;
  driver_image?: string | null;
  overall_driving_styles?: Record<string, unknown>;
  meta_data?: Record<string, unknown>;
  stage_specific_driving_styles?: Record<string, unknown>;
  roi_specific_driving_styles?: Record<string, unknown>;
};

export type HTTPValidationError = {
  detail?: Array<ValidationError>;
};

export type Message = {
  message: string;
};

export type NewsItem = {
  id: string;
  title: string;
  content: string;
  image_url: string;
  tags?: Array<string> | null;
  published_date: string;
};

export type NewsListResponse = {
  news: Array<NewsItem>;
};

export type NewsSummary = {
  id: string;
  genai_summary: string;
  tags?: Array<string> | null;
  published_date: string;
};

export type OptionVoterItem = {
  vote_id: string;
  user_id: string;
  user_name: string | null;
  user_email: string | null;
  voted_at: string;
};

export type OptionVoterListResponse = {
  option: string;
  total_voters: number;
  users: Array<OptionVoterItem>;
};

export type PollDetailResponse = {
  poll: PollItem;
  options: Array<PollOptionItem>;
};

export type PollItem = {
  id: string;
  question: string;
  created_at: string;
  updated_at: string;
  expires_at: string;
};

export type PollListResponse = {
  polls: Array<PollItem>;
};

export type PollOptionItem = {
  id: string;
  text: string;
};

export type PollResultItem = {
  option_id: string;
  option_text: string;
  votes: number;
};

export type PollResultsResponse = {
  poll: string;
  expires_at: string;
  results: Array<PollResultItem>;
};

export type PollVoteResponse = {
  message: string;
  option_id: string;
  vote_id: string;
};

export type PollVoterItem = {
  vote_id: string;
  user_id: string;
  user_name: string | null;
  user_email: string | null;
  option_id: string;
  option_text: string;
  voted_at: string;
};

export type PollVoterListResponse = {
  poll: string;
  total_voters: number;
  voters: Array<PollVoterItem>;
};

export type RallyItem = {
  id: string;
  name: string;
  status: string;
  genai_summary: string;
  meta_data?: Record<string, string> | null;
  created_at: string;
  updated_at: string;
};

export type RallyListResponse = {
  rallies: Array<RallyItem>;
};

export type SeasonItem = {
  id: string;
  year: number;
};

export type SeasonListResponse = {
  seasons: Array<SeasonItem>;
};

export type StageBase = {
  id: string;
  name: string;
};

export type StageCarItem = {
  id: string;
  name: string;
  meta_data?: Record<string, string> | null;
  created_at: string;
  updated_at: string;
};

export type StageDriverTelemetry = {
  telemetry_id: string;
  driver_id: string;
  data_points: Array<TelemetryDataPoint>;
  original_count: number;
  returned_count: number;
};

export type StageItem = {
  id: string;
  name: string;
  meta_data?: Record<string, string> | null;
  track_data?: Record<string, Record<string, string>> | null;
  roi_segmentation?: Record<string, string> | null;
  created_at: string;
  updated_at: string;
};

export type StageListResponse = {
  stages: Array<StageItem>;
};

export type StageListResponseWithRally = {
  stages: Array<StageWithRallyItem>;
};

export type StageTelemetryResponse = {
  stage_id: string;
  drivers: Array<StageDriverTelemetry>;
  total_drivers: number;
};

export type StageWithCarsItem = {
  stage_id: string;
  stage_name: string;
  cars: Array<StageCarItem>;
};

export type StageWithCarsListResponse = {
  stages: Array<StageWithCarsItem>;
};

export type StageWithRallyItem = {
  id: string;
  name: string;
  meta_data?: Record<string, string> | null;
  track_data?: Record<string, Record<string, string>> | null;
  roi_segmentation?: Record<string, string> | null;
  created_at: string;
  updated_at: string;
  rally_id: string;
};

export type TelemetryDataPoint = {
  telemetry_id: string;
  time: number;
  lat: number | null;
  lon: number | null;
  altitude: number | null;
  elapsed_time_s: number;
  p_f_brake_bar: number;
  p_r_brake_bar: number;
  pps_100_pct: number;
  rpm: number;
  sy_ac_s_vehicle_kph: number;
  sy_x_dist_stage_km: number;
  x_brake_mc_hand_mm: number;
  x_gear_pos: number;
  x_steer_angle_deg: number;
  p_f_brake_bar_norm: number;
  pss_norm: number;
  handbrake_norm: number;
  gear: number;
  speed: number;
  throttle: number;
  brake: number;
  acc_lon: number;
  acc_lat: number;
  acc_z: number;
};

export type TelemetryItem = {
  id: string;
  meta_data?: Record<string, string> | null;
  created_at: string;
  updated_at: string;
};

export type TelemetryItems = {
  telemetry: Array<TelemetryItem>;
};

export type Token = {
  access_token: string;
  token_type?: string;
};

export type UpdatePassword = {
  current_password: string;
  new_password: string;
};

export type UserCreate = {
  email: string;
  is_active?: boolean;
  is_superuser?: boolean;
  full_name?: string | null;
  password: string;
};

export type UserPublic = {
  email: string;
  is_active?: boolean;
  is_superuser?: boolean;
  full_name?: string | null;
  id: string;
};

export type UserRegister = {
  email: string;
  password: string;
  full_name?: string | null;
  access_password?: string | null;
};

export type UserUpdate = {
  email?: string | null;
  is_active?: boolean;
  is_superuser?: boolean;
  full_name?: string | null;
  password?: string | null;
};

export type UserUpdateMe = {
  full_name?: string | null;
  email?: string | null;
};

export type UsersPublic = {
  data: Array<UserPublic>;
  count: number;
};

export type ValidationError = {
  loc: Array<string | number>;
  msg: string;
  type: string;
};
