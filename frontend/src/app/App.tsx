import type { Component } from "solid-js";
import { A, Route, Router } from "@solidjs/router";

import { ApplicationListPage, CvPage, CvPreviewPage } from "@/domain/application";
import { ProfilePage } from "@/domain/personal";
import { GuidelinesCard, QualificationPage, RolePage } from "@/domain/qualification";
import { editorStack, main, navigation, shell } from "@/app/shell.css";

const Shell: Component<{ children?: unknown }> = (props) => (
  <div class={shell}>
    <nav class={navigation}>
      <A href="/" end>
        Profil
      </A>
      <A href="/applications">Aplikacje</A>
      <A href="/cv/preview">Podgląd CV</A>
    </nav>
    <main class={main}>{props.children as never}</main>
  </div>
);

const EditorPage: Component = () => (
  <div class={editorStack}>
    <ProfilePage />
    <RolePage />
    <QualificationPage />
    <GuidelinesCard />
  </div>
);

export const App: Component = () => (
  <Router root={Shell}>
    <Route path="/" component={EditorPage} />
    <Route path="/applications" component={ApplicationListPage} />
    <Route path="/cv/preview" component={CvPreviewPage} />
    <Route path="/cv/:applicationId" component={CvPage} />
  </Router>
);
